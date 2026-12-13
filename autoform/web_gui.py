import tkinter as tk
from tkinter import ttk, messagebox, filedialog, simpledialog
from .web import WebSession
from .security import Permissions
from pathlib import Path

def web_tab(app,frame):
    ttk.Label(frame,text='Automação experimental: apenas sites autorizados. Sem envio definitivo.').pack(anchor='w')
    url=ttk.Entry(frame); url.pack(fill='x'); url.insert(0,'http://127.0.0.1:8000/form.html')
    app.web_url_entry=url
    def launch():
        if not messagebox.askyesno('Permissão','Você tem autorização para testar esta origem? Use dados fictícios. Somente o exemplo integrado será carregado, sem navegação de rede.'):return
        try:
            choice=simpledialog.askinteger('Exemplo local','1 — Formulário básico\n2 — Formulário de duas etapas\n3 — Contexto, Shadow DOM e iframe isolado',minvalue=1,maxvalue=3,initialvalue=1,parent=frame)
            if choice is None:return
            name=('form.html','complex.html','contextual.html')[choice-1]
            from .desktop import chromium_override
            s=WebSession(app.profile,url.get(),executable_path=chromium_override(),fixture_html=(Path(__file__).resolve().parents[1]/"examples"/name).read_text(encoding="utf-8"))
        except Exception as exc:messagebox.showerror('Navegador',str(exc));return
        win=tk.Toplevel(app.root);win.title('Assistente web');win.geometry('850x450');win.transient(app.root);win.grab_set()
        tree=ttk.Treeview(win,columns=('tipo','estado','valor'),show='tree headings');tree.heading('#0',text='Campo')
        for k in ('tipo','estado','valor'):tree.heading(k,text=k);tree.column(k,width=150)
        tree.pack(fill='both',expand=True)
        def scan():
            try:
                tree.delete(*tree.get_children())
                for n,e in enumerate(s.scan()):tree.insert('','end',iid=str(n),text=e.info['label'],values=(e.info['type'],e.result['status'],e.result.get('value','')))
            except Exception as exc:messagebox.showerror('Análise',str(exc),parent=win)
        def apply():
            if not tree.selection():return
            n=int(tree.selection()[0]);e=s.entries[n];t=e.info['type'];kw={}
            if t=='file':
                if messagebox.askyesno('Anexo','Selecionar documento do cofre?',parent=win):
                    from .complex_forms import attachment_candidates
                    docs=attachment_candidates(app.profile,e.info['accept'])
                    if not docs: messagebox.showinfo('Anexo','Nenhum documento compatível.',parent=win);return
                    idx=simpledialog.askinteger('Anexo','\n'.join(f"{i}: {d['name']}" for i,d in enumerate(docs)),minvalue=0,maxvalue=len(docs)-1,parent=win)
                    if idx is None:return
                    kw['document_id']=docs[idx]['id']
                else:
                    p=filedialog.askopenfilename(parent=win)
                    if not p:return
                    kw['attachment']=p
            elif t in ('checkbox','radio'):kw['choice']=messagebox.askyesno('Escolha','Marcar este campo?',parent=win)
            if not messagebox.askyesno('Confirmar',f"Autorizar interação com {e.info['label']} nesta origem?",parent=win):return
            try:s.apply(n,approved=True,**kw)
            except Exception as exc:messagebox.showerror('Revisar',str(exc),parent=win)
            scan()
        def permission():
            if not tree.selection(): return
            e=s.entries[int(tree.selection()[0])]
            choice=messagebox.askyesnocancel("Permissão", "Bloquear este campo? Sim = bloquear; Não = voltar a solicitar aprovação.",parent=win)
            if choice is None:return
            try:Permissions(app.profile).set(s.site,e.info,"deny" if choice else "prompt",approved=True);app.changed()
            except Exception as exc:messagebox.showerror("Permissão",str(exc),parent=win)
        def map_site():
            form=simpledialog.askstring('Mapa','Identificador do formulário (sem dados pessoais):',parent=win)
            if not form:return
            if not messagebox.askyesno('Mapa','Salvar estrutura dos campos no cofre?',parent=win):return
            try:
                item=s.map_form(form,approved=True);app.changed()
                messagebox.showinfo('Mapa',f"Versão {item['version']}\n{item['diff']}",parent=win)
            except Exception as exc:messagebox.showerror('Mapa',str(exc),parent=win)
        def custom():
            try:
                items=s.custom_options()
                if not items:raise ValueError('Nenhuma lista ARIA encontrada.')
                index=simpledialog.askinteger('Lista','\n'.join(f"{i}: {x['label']}" for i,x in enumerate(items)),minvalue=0,maxvalue=len(items)-1,parent=win)
                if index is None:return
                label=simpledialog.askstring('Opção','Texto exato da opção:',parent=win)
                if label and messagebox.askyesno('Confirmar','Autorizar seleção e revisar resultado?',parent=win):s.choose_custom(items[index]['handle'],label,approved=True);scan()
            except Exception as exc:messagebox.showerror('Lista',str(exc),parent=win)
        def ai_field():
            if not tree.selection():return
            from .complex_forms import suggest, approved_mapping
            try:
                n=int(tree.selection()[0]); result=suggest(s,n)
                key=simpledialog.askstring('Associação',str(result)+'\nInforme chave do perfil para confirmar (ou cancelar):',parent=win)
                if key and messagebox.askyesno('Confirmar','Memorizar associação neste formulário?',parent=win):
                    approved_mapping(s,n,key,approved=True);app.changed();scan()
            except Exception as exc:messagebox.showerror('Associação',str(exc),parent=win)
        def step():
            from .complex_forms import click_fixture
            label=simpledialog.askstring('Componente local','Texto exato do botão de teste:',parent=win)
            if label and messagebox.askyesno('Confirmar','Interagir com componente local?',parent=win):
                try:click_fixture(s,'button',label,approved=True);scan()
                except Exception as exc:messagebox.showerror('Componente',str(exc),parent=win)
        ttk.Button(win,text='Associar campo (offline)',command=ai_field).pack(anchor='w')
        ttk.Button(win,text='Etapa / calendário de teste',command=step).pack(anchor='w')
        def close():
            try:
                s.report();app.changed()
            finally:
                try:s.close()
                finally:win.destroy()
        def discard():
            try:s.close()
            finally:win.destroy()
        app.register_session_window(win,discard)
        for label,fn in [('Analisar novamente',scan),('Aplicar campo selecionado',apply),('Permissão do campo',permission),('Salvar mapa',map_site),('Lista ARIA',custom),('Encerrar e registrar relatório',close)]:ttk.Button(win,text=label,command=fn).pack(side='left',padx=5,pady=6)
        win.protocol('WM_DELETE_WINDOW',close);scan()
    ttk.Button(frame,text='Abrir navegador autorizado',command=launch).pack(anchor='w',pady=8)
    ttk.Label(frame,text='Instale Chromium: PREPARAR_NAVEGADOR.cmd (modo fonte).\nOu configure AUTOFORM_CHROMIUM com caminho absoluto de navegador de teste compatível.\nRelatórios ficam no cofre após Salvar.').pack(anchor='w')
