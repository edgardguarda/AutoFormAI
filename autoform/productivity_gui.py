import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from concurrent.futures import ThreadPoolExecutor
import copy,json
from .productivity import execute, COMMANDS, reminders, settings, compare_offer
from .google_read import request,SCOPES
from .jobs import Jobs
from .google_oauth import authorize

def productivity_tab(app,frame):
    profile=app.profile
    ttk.Label(frame,text='Assistente local — comandos e produtividade').pack(anchor='w')
    cmd=ttk.Combobox(frame,values=list(COMMANDS));cmd.set('painel');cmd.pack(fill='x')
    choices={f"{j['role']} | {j['company']} | {j['id']}":j['id'] for j in Jobs(profile).data}
    ttk.Label(frame,text='Vaga opcional').pack(anchor='w');job=ttk.Combobox(frame,values=['',*choices],state='readonly');job.pack(fill='x')
    output=tk.Text(frame,height=12,wrap='word');output.pack(fill='both',expand=True)
    status=tk.StringVar();ttk.Label(frame,textvariable=status).pack(anchor='w')
    active=[None]
    executor=[None]
    def show(v):
        output.delete('1.0','end');output.insert('1.0',v if isinstance(v,str) else json.dumps(v,ensure_ascii=False,indent=2))
    def start(fn):
        if active[0] is not None:return
        pool=ThreadPoolExecutor(max_workers=1);executor[0]=pool;future=pool.submit(fn);active[0]=future;status.set('Processando…')
        def poll():
            if not frame.winfo_exists() or app.profile is not profile:
                future.cancel();pool.shutdown(wait=False,cancel_futures=True);return
            if not future.done():frame.after(100,poll);return
            try:show(future.result());status.set('Concluído')
            except Exception:status.set('Falha na operação. Revise parâmetros e permissões.')
            finally:active[0]=None;executor[0]=None;pool.shutdown(wait=False)
        frame.after(100,poll)
    def run():
        snapshot=copy.deepcopy(profile);c=cmd.get();jid=choices.get(job.get());start(lambda:execute(snapshot,c,jid))
    def google(oauth=False):
        if active[0] is not None:return
        service=simpledialog.askstring('Google','Serviço: gmail, drive ou calendar',parent=frame)
        if service not in SCOPES:return
        if not messagebox.askyesno('Consentimento','Consulta somente leitura. Escopo: '+SCOPES[service],parent=frame):return
        if oauth:
            client=simpledialog.askstring('OAuth','Client ID de aplicativo desktop (Google Cloud)',parent=frame)
            if not client:return
            secret=simpledialog.askstring('OAuth','Client secret desktop (não salvo)',show='*',parent=frame)
            if not secret:return
        else:
            token=simpledialog.askstring('OAuth','Token de acesso temporário (não salvo)',show='*',parent=frame)
            if not token:return
        q=simpledialog.askstring('Consulta','Pesquisa Gmail (opcional)',parent=frame) if service=='gmail' else ''
        if oauth:start(lambda:request(service,authorize(client,secret,service,consent=True),consent=True,query=q or ''))
        else:start(lambda:request(service,token,consent=True,query=q or ''))
    def alert():show(reminders(profile,hours=profile.data.get('productivity_settings',{}).get('reminder_hours',24)))
    def config():
        h=simpledialog.askinteger('Lembretes','Antecedência em horas (0–168)',minvalue=0,maxvalue=168,parent=frame)
        if h is not None:settings(profile,h);app.changed()
    def task():
        jid=choices.get(job.get())
        if not jid:return
        title=simpledialog.askstring('Tarefa','Descrição',parent=frame)
        if not title:return
        due=simpledialog.askstring('Tarefa','Prazo ISO 8601 com fuso (opcional)',parent=frame)
        try:Jobs(profile).add_task(jid,title,due or None);app.changed();alert()
        except ValueError as e:messagebox.showerror('Tarefa',str(e),parent=frame)
    def offer():
        vals=[]
        for label in ('Salário mensal','Benefícios mensais','Custos mensais','Horas mensais'):
            v=simpledialog.askstring('Proposta',label,parent=frame)
            if v is None:return
            vals.append(v)
        try:show(compare_offer(*vals))
        except ValueError as e:messagebox.showerror('Proposta',str(e),parent=frame)
    bar=ttk.Frame(frame);bar.pack(fill='x')
    for label,fn in [('Executar',run),('Google token',google),('Google OAuth',lambda:google(True)),('Lembretes',alert),('Nova tarefa',task),('Proposta',offer),('Configurar',config)]:ttk.Button(bar,text=label,command=fn).pack(side='left')
    cmd.bind('<Return>',lambda e:run())
    def destroy(e):
        if e.widget is frame and active[0] is not None:
            active[0].cancel()
            if executor[0] is not None:executor[0].shutdown(wait=False,cancel_futures=True)
    frame.bind('<Destroy>',destroy,add='+')
