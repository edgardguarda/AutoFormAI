"""Interface desktop experimental, sem rede ou dependência de servidor."""
import tkinter as tk
from tkinter import ttk, messagebox, filedialog, simpledialog
from pathlib import Path
import json
from .profile import Profile, CATALOG, RECORDS
from .core import suggest
from .desktop import data_dir, summary
from . import __version__

class App:
    def __init__(self,root):
        self.root=root; self.profile=None; self.password=None; self.path=None; self.dirty=False; self.session_windows={}
        root.title(f'AutoForm AI | {__version__} • experimental'); root.geometry('1100x720'); root.minsize(760,520)
        style=ttk.Style(root)
        if 'clam' in style.theme_names(): style.theme_use('clam')
        style.configure('TButton',padding=(8,5)); style.configure('Treeview',rowheight=26)
        root.bind('<Control-s>',lambda e:self.save()); root.bind('<Control-l>',lambda e:self.lock()); root.bind('<Control-o>',lambda e:self.open()); root.bind('<F1>',lambda e:self.diagnostics())
        root.protocol('WM_DELETE_WINDOW',self.close)
        top=ttk.Frame(root,padding=12); top.pack(fill='x')
        ttk.Label(top,text='AutoForm AI',font=('Arial',22,'bold')).pack(side='left')
        for text,fn in [('Novo cofre',self.new),('Abrir cofre',self.open),('Salvar',self.save),('Bloquear',self.lock),('Diagnóstico',self.diagnostics)]: ttk.Button(top,text=text,command=fn).pack(side='right',padx=3)
        self.status=tk.StringVar(value='Abra ou crie um cofre. Use apenas dados fictícios nesta versão experimental.')
        ttk.Label(root,textvariable=self.status,padding=8).pack(fill='x',side='bottom')
        self.body=ttk.Frame(root,padding=12); self.body.pack(fill='both',expand=True)
        self.render()
        self.root.after(60000,self.reminder_tick)
    def reminder_tick(self):
        try:
            if self.profile is not None:
                from .productivity import reminders
                n=len(reminders(self.profile,hours=self.profile.data.get('productivity_settings',{}).get('reminder_hours',24)))
                if hasattr(self,'reminder_text'):self.reminder_text.set(f'Lembretes: {n} compromisso(s) ou tarefa(s) no período')
        except (ValueError,TypeError,KeyError):pass
        self.root.after(60000,self.reminder_tick)
    def register_session_window(self,win,cleanup=None):
        self.session_windows[win]=cleanup or win.destroy
        def removed(event):
            if event.widget is win:self.session_windows.pop(win,None)
        win.bind('<Destroy>',removed,add='+')
    def clear_session_windows(self):
        for win,cleanup in list(self.session_windows.items()):
            try:
                if win.winfo_exists():cleanup()
            except Exception:
                try:win.destroy()
                except tk.TclError:pass
        self.session_windows.clear()
    def render(self):
        for w in self.body.winfo_children(): w.destroy()
        if not self.profile:
            ttk.Label(self.body,text='Seu perfil universal',font=('Arial',18)).pack(pady=30)
            ttk.Label(self.body,text='Comece com um cofre de teste. Nenhum cadastro real é necessário.').pack(pady=8)
            for label,fn in [('1. Criar cofre de teste',self.new),('2. Criar demonstração fictícia',lambda:self.new(demo=True)),('Abrir cofre existente',self.open),('3. Verificar dependências',self.diagnostics),('4. Recuperar backup',self.restore)]:
                ttk.Button(self.body,text=label,command=fn).pack(pady=5,ipadx=16)
            return
        nav=ttk.Frame(self.body); nav.pack(side='left',fill='y',padx=(0,10))
        ttk.Label(nav,text='Módulos',font=('Arial',12,'bold')).pack(anchor='w')
        tabs=ttk.Notebook(self.body); tabs.pack(fill='both',expand=True)
        home=ttk.Frame(tabs,padding=16); tabs.add(home,text='Início'); self.dashboard(home)
        for group,items in CATALOG.items():
            frame=ttk.Frame(tabs,padding=10); tabs.add(frame,text=group); self.fact_tab(frame,items)
        for kind in RECORDS:
            frame=ttk.Frame(tabs,padding=10); tabs.add(frame,text=kind.capitalize()); self.record_tab(frame,kind)
        from .documents_gui import document_tab
        frame=ttk.Frame(tabs,padding=12); tabs.add(frame,text='Documentos'); document_tab(self,frame)
        frame=ttk.Frame(tabs,padding=12); tabs.add(frame,text='Simulador'); self.simulator(frame)
        from .semantic_gui import semantic_tab
        frame=ttk.Frame(tabs,padding=12); tabs.add(frame,text="Inteligência"); semantic_tab(self,frame)
        from .ai_gui import ai_tab
        frame=ttk.Frame(tabs,padding=12); tabs.add(frame,text='IA avançada'); ai_tab(self,frame)
        from .career_gui import career_tab
        frame=ttk.Frame(tabs,padding=12); tabs.add(frame,text='Carreira IA'); career_tab(self,frame)
        from .web_gui import web_tab
        frame=ttk.Frame(tabs,padding=12); tabs.add(frame,text='Web'); web_tab(self,frame); self.web_tab_frame=frame; self.tabs=tabs
        from .sites_gui import sites_tab
        frame=ttk.Frame(tabs,padding=12); tabs.add(frame,text='Sites'); sites_tab(self,frame)
        from .jobs_gui import jobs_tab
        frame=ttk.Frame(tabs,padding=12); tabs.add(frame,text='Empregos'); jobs_tab(self,frame)
        from .productivity_gui import productivity_tab
        frame=ttk.Frame(tabs,padding=12); tabs.add(frame,text='Produtividade'); productivity_tab(self,frame)
        tabs.enable_traversal()
        self.root.bind('<Control-s>',lambda e:self.save())
        self.root.bind('<Control-l>',lambda e:self.lock())
        frame=ttk.Frame(tabs,padding=12); tabs.add(frame,text='Histórico')
        self.history=tk.Listbox(frame); self.history.pack(fill='both',expand=True); self.refresh_history()
        menu=ttk.Combobox(nav,state='readonly',width=24,values=[tabs.tab(t,'text') for t in tabs.tabs()]); menu.pack(pady=8); menu.current(0)
        menu.bind('<<ComboboxSelected>>',lambda e:tabs.select(menu.current()))
        tabs.bind('<<NotebookTabChanged>>',lambda e:menu.current(tabs.index(tabs.select())))
        for label,fn in [('Backup versionado',self.backup),('Verificar backups',self.verify_backups),('Recuperar backup',self.restore),('Revogar pareamento',self.revoke_mobile),('Diagnóstico (F1)',self.diagnostics)]: ttk.Button(nav,text=label,command=fn).pack(fill='x',pady=3)
        self.nav=menu
    def refresh_history(self):
        if hasattr(self,'history') and self.history.winfo_exists():
            self.history.delete(0,'end')
            for h in reversed(self.profile.data['history']): self.history.insert('end',f"{h['at'][:19]} | {h['action']} | {h['key']}")
    def changed(self):
        self.dirty=True; self.status.set('Alterações não salvas. Clique em Salvar.'); self.refresh_history()
        if hasattr(self,'dashboard_text'): self.dashboard_text.set(self.dashboard_summary())
    def dashboard_summary(self):
        d=summary(self.profile); return f"Campos confirmados: {d['confirmed']} / {d['catalog']} | Registros profissionais: {d['records']}"
    def dashboard(self,frame):
        ttk.Label(frame,text='Central de trabalho',font=('Arial',20,'bold')).pack(anchor='w',pady=8)
        self.dashboard_text=tk.StringVar(value=self.dashboard_summary())
        self.reminder_text=tk.StringVar(value='Lembretes: atualização a cada minuto')
        ttk.Label(frame,textvariable=self.reminder_text).pack(anchor='w')
        ttk.Label(frame,textvariable=self.dashboard_text).pack(anchor='w',pady=8)
        ttk.Label(frame,text='Navegação externa desativada. Use somente dados fictícios.',wraplength=500).pack(anchor='w',pady=8)
        from .quality_gui import quality_window
        ttk.Button(frame,text='Revisão de qualidade e requisitos',command=lambda:quality_window(self)).pack(fill='x',pady=4)
        for name in ('Documentos','Carreira IA','Empregos','Produtividade','Web'):
            ttk.Button(frame,text=name,command=lambda n=name:self.goto(n)).pack(fill='x',pady=4)
    def goto(self,name):
        for t in self.tabs.tabs():
            if self.tabs.tab(t,'text')==name: self.tabs.select(t); return
    def diagnostics(self):
        from .doctor import report
        from .desktop import ocr_status,browser_status
        from concurrent.futures import ThreadPoolExecutor
        win=tk.Toplevel(self.root); win.title('Diagnóstico local'); win.geometry('650x450')
        out=tk.Text(win,wrap='word'); out.pack(fill='both',expand=True); out.insert('end','Verificando dependências…'); out.configure(state='disabled')
        executor=ThreadPoolExecutor(max_workers=1)
        def work(): return {**report(),'ocr':ocr_status(),'chromium_playwright':browser_status()}
        future=executor.submit(work); executor.shutdown(wait=False)
        def poll():
            if not win.winfo_exists():return
            if not future.done():win.after(100,poll);return
            try: result=json.dumps(future.result(),ensure_ascii=False,indent=2)
            except Exception: result='Falha na verificação local.'
            out.configure(state='normal');out.delete('1.0','end');out.insert('end',result);out.configure(state='disabled')
        win.after(100,poll)
    def backup(self):
        from .backup import versioned
        if not self.profile:return
        if self.dirty and (not messagebox.askyesno('Backup','Salvar alterações antes do backup?') or not self.save()):return
        folder=filedialog.askdirectory(title='Pasta para backups criptografados')
        if not folder:return
        try: versioned(self.path,folder,self.password); messagebox.showinfo('Backup','Cópia criptografada criada e autenticada.')
        except Exception: messagebox.showerror('Backup','Não foi possível criar a cópia. Verifique a pasta e o cofre.')
    def verify_backups(self):
        if not self.profile:return
        folder=filedialog.askdirectory(title='Pasta de backups para verificar (até 10 recentes)')
        if not folder:return
        from .backup import inspect_backups
        try:
            result=inspect_backups(folder,self.password)
            messagebox.showinfo('Backups',f"Verificados: {result['checked']} | Autenticados: {result['valid']} | Falhas: {result['invalid']} | Não verificados: {result['remaining']}")
        except Exception:messagebox.showerror('Backups','Não foi possível verificar as cópias.')
    def restore(self):
        from .backup import recover
        folder=filedialog.askdirectory(title='Pasta de backups')
        if not folder:return
        dest=filedialog.asksaveasfilename(title='Novo cofre recuperado',defaultextension='.afa',filetypes=[('Cofre AutoForm','*.afa')])
        if not dest:return
        pw=simpledialog.askstring('Recuperação','Senha do backup',show='*')
        if not pw or not messagebox.askyesno('Recuperação','Restaurar para novo arquivo sem substituir o cofre aberto?'):return
        try: recover(folder,dest,pw,approved=True); messagebox.showinfo('Recuperação','Cópia restaurada. Use Abrir cofre para acessá-la.')
        except Exception: messagebox.showerror('Recuperação','Não foi possível restaurar uma cópia autenticada.')
    def revoke_mobile(self):
        if not self.profile:return
        path=filedialog.askopenfilename(title='Ticket seletivo protegido pelo cofre (não o pacote do celular)',filetypes=[('Ticket AFS','*.afs')])
        if not path or not messagebox.askyesno('Revogar pareamento','Bloquear futuras importações deste pareamento neste cofre? Não apaga dados já compartilhados; restauração de cópia antiga pode desfazer o bloqueio.'):return
        try:
            from .mobile_sync import revoke
            from .transfer import decode,LIMIT
            from .vault import read_bounded
            result=revoke(self.profile.data,decode(read_bounded(path,LIMIT),self.password),approved=True)
            # Preserve live module references; only replace the denylist.
            self.profile.data['revoked_pairings']=result['revoked_pairings']; self.changed()
            messagebox.showinfo('Pareamento','Revogação registrada. Salve o cofre para persistir a alteração.')
        except Exception:messagebox.showerror('Pareamento','Ticket inválido ou revogação não concluída.')
    def fact_tab(self,frame,items):
        tree=ttk.Treeview(frame,columns=('value','source','confirmed'),show='tree headings',selectmode='browse'); tree.heading('#0',text='Campo'); tree.column('#0',width=180)
        for k,t in [('value','Valor'),('source','Origem'),('confirmed','Confirmado')]: tree.heading(k,text=t); tree.column(k,width=150)
        tree.pack(fill='both',expand=True)
        def refresh():
            tree.delete(*tree.get_children())
            for key,label in items:
                f=self.profile.data['facts'].get(key,{}); tree.insert('','end',iid=key,text=label,values=(f.get('value',''),f.get('source',''),'Sim' if f.get('confirmed') else 'Não'))
        def edit():
            if not tree.selection(): return
            key=tree.selection()[0]; f=self.profile.data['facts'].get(key,{})
            self.dialog(dict(items)[key],['Valor','Origem'],[f.get('value',''),f.get('source','Cadastro manual')],f.get('confirmed',False),lambda vals,ok: self.profile.set_fact(key,vals[0],vals[1],ok),refresh)
        def delete():
            if tree.selection() and messagebox.askyesno('Excluir','Remover campo? O histórico será preservado.'):
                self.profile.delete_fact(tree.selection()[0]); refresh(); self.changed()
        ttk.Button(frame,text='Editar campo',command=edit).pack(side='left',pady=8); ttk.Button(frame,text='Remover',command=delete).pack(side='left',padx=5); tree.bind('<Double-1>',lambda e:edit()); refresh()
    def record_tab(self,frame,kind):
        cols=RECORDS[kind][:4]; tree=ttk.Treeview(frame,columns=cols,show='headings',selectmode='browse')
        for c in cols: tree.heading(c,text=c); tree.column(c,width=130)
        tree.pack(fill='both',expand=True)
        def refresh():
            tree.delete(*tree.get_children())
            for r in self.profile.data['records'][kind]: tree.insert('','end',iid=r['id'],values=r['values'][:4])
        def edit(existing=False):
            rid=tree.selection()[0] if existing and tree.selection() else None
            if existing and not rid:return
            r=next((r for r in self.profile.data['records'][kind] if r['id']==rid),{})
            labels=[*RECORDS[kind],'Origem']; labels[2]+=' (AAAA-MM-DD)'; labels[3]+=' (AAAA-MM-DD ou vazio)'
            self.dialog(kind.capitalize(),labels,[*r.get('values',['']*5),r.get('source','Cadastro manual')],r.get('confirmed',False),lambda v,c:self.profile.add_record(kind,v[:5],v[5],c,rid),refresh)
        def delete():
            if tree.selection() and messagebox.askyesno('Excluir','Remover registro?'):
                self.profile.delete_record(kind,tree.selection()[0]); refresh(); self.changed()
        for label,fn in [('Adicionar',edit),('Editar',lambda:edit(True)),('Remover',delete)]: ttk.Button(frame,text=label,command=fn).pack(side='left',padx=3,pady=8)
        refresh()
    def dialog(self,title,labels,values,confirmed,commit,refresh):
        win=tk.Toplevel(self.root); win.title(title); win.transient(self.root); win.grab_set(); entries=[]; self.register_session_window(win)
        for i,(label,val) in enumerate(zip(labels,values)):
            ttk.Label(win,text=label).grid(row=i,column=0,padx=10,pady=6,sticky='w'); ent=tk.Text(win,width=48,height=3,wrap='word'); ent.insert('1.0',val); ent.grid(row=i,column=1,padx=10,pady=6); entries.append(ent)
        checked=tk.BooleanVar(value=confirmed); ttk.Checkbutton(win,text='Confirmo que as informações são verdadeiras',variable=checked).grid(row=len(labels),columnspan=2)
        def apply():
            try: commit([e.get('1.0','end-1c') for e in entries],checked.get())
            except Exception as e: messagebox.showerror('Dados inválidos',str(e),parent=win); return
            refresh(); self.changed(); win.destroy()
        ttk.Button(win,text='Aplicar',command=apply).grid(row=len(labels)+1,columnspan=2,pady=10)
    def simulator(self,frame):
        fields={}
        for name in ['Pergunta do site','Contexto','Limite de caracteres']:
            ttk.Label(frame,text=name).pack(anchor='w'); e=ttk.Entry(frame); e.pack(fill='x',pady=5); fields[name]=e
        output=tk.Text(frame,height=8,wrap='word'); output.pack(fill='both',expand=True,pady=8)
        def run():
            try:
                raw=fields['Limite de caracteres'].get(); limit=int(raw) if raw else None
                if limit is not None and limit<0: raise ValueError('Limite negativo')
                result=suggest(fields['Pergunta do site'].get(),self.profile.facts(),context=fields['Contexto'].get(),max_length=limit)
                output.delete('1.0','end'); output.insert('1.0',json.dumps(result,ensure_ascii=False,indent=2))
            except ValueError as e: messagebox.showerror('Erro',str(e))
        ttk.Button(frame,text='Interpretar campo',command=run).pack()
    def can_leave(self):
        if not self.dirty:return True
        choice=messagebox.askyesnocancel('Alterações pendentes','Salvar antes de sair?')
        return False if choice is None else self.save() if choice else True
    def new(self,demo=False):
        if not self.can_leave():return
        folder=data_dir()
        try: folder.mkdir(parents=True,exist_ok=True,mode=0o700)
        except OSError: folder=Path.home()
        p=filedialog.asksaveasfilename(initialdir=str(folder),defaultextension='.afa',filetypes=[('Cofre AutoForm','*.afa')]);
        if not p:return
        if Path(p).exists(): messagebox.showerror('Cofre','Escolha um arquivo novo.'); return
        password=simpledialog.askstring('Senha','Senha com pelo menos 12 caracteres',show='*')
        if not password:return
        if password!=simpledialog.askstring('Senha','Repita a senha',show='*'): messagebox.showerror('Senha','Senhas diferentes');return
        try:
            from .quality import demo_profile
            profile=demo_profile() if demo else Profile(); profile.save(p,password)
        except Exception as e:messagebox.showerror('Erro',str(e));return
        self.clear_session_windows()
        self.profile,self.path,self.password,self.dirty=profile,p,password,False; self.render(); self.status.set('Cofre criado.')
    def open(self):
        if not self.can_leave():return
        p=filedialog.askopenfilename(filetypes=[('Cofre AutoForm','*.afa')]);
        if not p:return
        password=simpledialog.askstring('Senha','Senha do cofre',show='*')
        if password is None:return
        try: profile=Profile.open(p,password)
        except Exception:messagebox.showerror('Erro','Senha incorreta ou cofre inválido.');return
        self.clear_session_windows()
        self.profile,self.path,self.password,self.dirty=profile,p,password,False; self.render(); self.status.set('Cofre aberto.')
    def save(self):
        if not self.profile:return False
        try:self.profile.save(self.path,self.password)
        except Exception as e:messagebox.showerror('Erro',str(e));return False
        self.dirty=False;self.status.set('Cofre salvo.');return True
    def lock(self):
        if not self.can_leave():return
        self.clear_session_windows()
        self.profile=self.password=self.path=None;self.dirty=False;self.render();self.status.set('Cofre bloqueado.')
    def close(self):
        if self.can_leave():
            self.clear_session_windows(); self.root.destroy()

def main():
    root=tk.Tk(); App(root); root.mainloop()
if __name__=='__main__':main()
