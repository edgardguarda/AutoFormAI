import tkinter as tk
from tkinter import ttk, messagebox
from .ai import Engine, Provider
from .semantic import Field
from .document_ai import DocumentIndex, verified_writer, ats_report
from concurrent.futures import ThreadPoolExecutor
import copy, json
from .profile import Profile
from .career import export, archive
from tkinter import filedialog

def ai_tab(app,frame):
    backend=tk.StringVar(value='offline'); model=tk.StringVar(value=''); kind=tk.StringVar(value='carta'); mode=tk.StringVar(value='redacao')
    for label,var,options in [('Provedor',backend,('offline','ollama','openai')),('Tipo',kind,('curriculo','carta','mensagem','resumo')),('Operação',mode,('redacao','campo','documentos','ATS'))]:
        ttk.Label(frame,text=label).pack(anchor='w'); ttk.Combobox(frame,textvariable=var,values=options,state='readonly').pack(fill='x')
    ttk.Label(frame,text='Modelo (opcional no modo offline)').pack(anchor='w'); ttk.Entry(frame,textvariable=model).pack(fill='x')
    ttk.Label(frame,text='Vaga ou pergunta do formulário (sem dados pessoais)').pack(anchor='w'); query=tk.Text(frame,height=4); query.pack(fill='x')
    lim=ttk.Entry(frame); ttk.Label(frame,text='Limite de caracteres opcional').pack(anchor='w'); lim.pack(fill='x')
    output=tk.Text(frame,height=8,wrap='word',state='disabled'); output.pack(fill='both',expand=True); state={}
    def show(text):
        output.configure(state='normal'); output.delete('1.0','end'); output.insert('1.0',text); output.configure(state='disabled')
    executor=ThreadPoolExecutor(max_workers=1)
    pending=None; discarded=False
    def destroy(event):
        if event.widget is frame: executor.shutdown(wait=False,cancel_futures=True); state.clear()
    frame.bind('<Destroy>',destroy,add='+')
    def run():
        nonlocal pending, discarded
        from tkinter import simpledialog
        if pending is not None: return
        discarded=False; state.clear(); show('')
        try:
            provider=None; operation=mode.get(); q=query.get('1.0','end-1c'); k=kind.get()
            limit=int(lim.get()) if lim.get() else None
            if backend.get()!='offline' and operation in ('redacao','campo'):
                if not messagebox.askyesno('Consentimento','Redação envia somente IDs e pontuações; interpretação envia a pergunta e rótulos. Não inclua dados pessoais na pergunta. Autoriza?'):return
                key=simpledialog.askstring('API','Chave da API (não armazenada)',show='*') if backend.get()=='openai' else None
                provider=Provider(backend.get(),model.get(),consent=True,api_key=key)
            original=app.profile; snapshot=Profile(copy.deepcopy(original.data))
            def work():
                if operation=='campo': return None,Engine(provider).field(snapshot,Field(q))
                if operation=='documentos':
                    from .document_ai import verify_excerpt
                    results=DocumentIndex(snapshot).search(q)
                    return None,[dict(r,integridade_textual=verify_excerpt(snapshot,r)) for r in results]
                if operation=='ATS': return None,ats_report(snapshot,q)
                draft=verified_writer(snapshot,k,q,provider,limit=limit); return draft,draft.text
            pending=executor.submit(work); show('Processando…')
            def poll():
                nonlocal pending
                if not pending.done(): frame.after(100,poll); return
                future=pending; pending=None
                if discarded: show('Resultado descartado.'); return
                show('')
                if app.profile is not original or original.data!=snapshot.data:
                    show('Perfil alterado; repita a consulta.'); return
                try:
                    draft,result=future.result()
                    if draft: state.update(draft=draft,vacancy=q,baseline=snapshot.data)
                    show(result if isinstance(result,str) else json.dumps(result,ensure_ascii=False,indent=2))
                except Exception: messagebox.showerror('IA','Operação não concluída. Verifique os parâmetros e o provedor.')
            frame.after(100,poll)
        except Exception: messagebox.showerror('IA','Configuração inválida ou autorização ausente.')
    def cancel():
        nonlocal discarded
        if pending is not None:
            discarded=True; pending.cancel(); state.clear(); show('Cancelamento solicitado; chamadas em curso podem terminar.')
    def current():
        return app.profile is not None and 'draft' in state and app.profile.data==state['baseline']
    def save():
        if current() and messagebox.askyesno('Revisão','Confirma a revisão do documento?'):
            archive(app.profile,state['draft'],vacancy=state['vacancy']); state['baseline']=copy.deepcopy(app.profile.data); app.changed()
    def out():
        if not current() or not messagebox.askyesno('Exportar','Arquivo sem criptografia. Continuar?'):return
        p=filedialog.asksaveasfilename(defaultextension='.pdf',filetypes=[('PDF','*.pdf'),('Word','*.docx'),('Texto','*.txt')])
        if p and current():
            try: export(state['draft'],p,template=template.get())
            except Exception: messagebox.showerror('Exportação','Não foi possível exportar. Verifique o destino.')
    template=tk.StringVar(value="classico")
    ttk.Label(frame,text="Modelo de exportação").pack(anchor="w")
    ttk.Combobox(frame,textvariable=template,values=("classico","compacto"),state="readonly").pack(anchor="w")
    bar=ttk.Frame(frame);bar.pack(fill='x')
    for text,fn in [('Gerar / interpretar',run),('Descartar resultado',cancel),('Salvar revisado',save),('Exportar',out)]:ttk.Button(bar,text=text,command=fn).pack(side='left')
