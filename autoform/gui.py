"""Interface desktop experimental, sem rede ou dependência de servidor."""
import tkinter as tk
from tkinter import ttk, messagebox, filedialog, simpledialog
from pathlib import Path
import json
from copy import deepcopy
from .profile import Profile, CATALOG, RECORDS
from .core import suggest
from .desktop import data_dir, summary
from . import __version__

class App:
    def __init__(self,root):
        self.root=root; self.profile=None; self.password=None; self.path=None; self.dirty=False; self.session_windows={}; self.form_drafts=[]
        root.title(f'AutoForm AI | {__version__} • experimental'); root.geometry('1200x800'); root.minsize(900,600)
        style=ttk.Style(root)
        if 'clam' in style.theme_names(): style.theme_use('clam')
        root.configure(background='#f1f5f9')
        root.option_add('*Font', 'Segoe UI 10')
        style.configure('.', font=('Segoe UI',10), background='#f1f5f9', foreground='#172b45')
        style.configure('TButton',padding=(12,8),background='#e2e8f0',borderwidth=0)
        style.map('TButton',background=[('active','#cbd5e1')])
        style.configure('Primary.TButton',background='#1759b5',foreground='white')
        style.map('Primary.TButton',background=[('active','#12458c')],foreground=[('disabled','#cbd5e1')])
        style.configure('Treeview',rowheight=32,background='white',fieldbackground='white')
        style.configure('Treeview.Heading',font=('Segoe UI',10,'bold'),padding=6)
        style.configure('TEntry',padding=6,fieldbackground='white')
        style.configure('Card.TFrame',background='white')
        style.configure('Card.TLabel',background='white')
        style.configure('Title.TLabel',font=('Segoe UI',22,'bold'))
        style.configure('Muted.TLabel',foreground='#475569')
        style.layout('Workspace.TNotebook.Tab',[])
        style.configure('Workspace.TNotebook',borderwidth=0,tabmargins=0)
        root.bind('<Control-s>',lambda e:self.save()); root.bind('<Control-l>',lambda e:self.lock()); root.bind('<Control-o>',lambda e:self.open()); root.bind('<F1>',lambda e:self.diagnostics())
        root.protocol('WM_DELETE_WINDOW',self.close)
        top=ttk.Frame(root,padding=12); top.pack(fill='x')
        ttk.Label(top,text='AutoForm AI',style='Title.TLabel').pack(side='left')
        ttk.Label(top,text='  |  Espaço de trabalho',style='Muted.TLabel').pack(side='left')
        for text,fn in [('Novo cofre',self.new),('Abrir cofre',self.open),('Salvar cofre',self.save),('Bloquear',self.lock),('Diagnóstico',self.diagnostics)]: ttk.Button(top,text=text,command=fn).pack(side='right',padx=3)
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
        self.form_drafts=[]
        for w in self.body.winfo_children(): w.destroy()
        if not self.profile:
            ttk.Label(self.body,text='Seu perfil universal',font=('Arial',18)).pack(pady=30)
            ttk.Label(self.body,text='Comece com um cofre de teste. Nenhum cadastro real é necessário.').pack(pady=8)
            for label,fn in [('1. Criar cofre de teste',self.new),('2. Criar demonstração fictícia',lambda:self.new(demo=True)),('Abrir cofre existente',self.open),('3. Verificar dependências',self.diagnostics),('4. Recuperar backup',self.restore)]:
                ttk.Button(self.body,text=label,command=fn).pack(pady=5,ipadx=16)
            return
        nav=ttk.Frame(self.body); nav.pack(side='left',fill='y',padx=(0,10))
        ttk.Label(nav,text='Módulos',font=('Arial',12,'bold')).pack(anchor='w')
        tabs=ttk.Notebook(self.body,style='Workspace.TNotebook'); tabs.pack(fill='both',expand=True)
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
        names=[tabs.tab(t,'text') for t in tabs.tabs()]
        menu=ttk.Combobox(nav,state='readonly',width=24,values=names); menu.current(0)
        navigation=tk.Listbox(nav,width=25,height=len(names),font=('Segoe UI',10),background='#172b45',foreground='#e2e8f0',selectbackground='#2563eb',selectforeground='white',borderwidth=0,highlightthickness=0,exportselection=False,activestyle='none')
        navigation.pack(fill='both',expand=True,pady=(8,12))
        for name in names:navigation.insert('end','  '+name)
        navigation.selection_set(0)
        def select_page(event=None):
            selected=navigation.curselection()
            if selected:tabs.select(selected[0])
        def sync_page(event=None):
            index=tabs.index(tabs.select()); menu.current(index)
            navigation.selection_clear(0,'end'); navigation.selection_set(index); navigation.see(index)
        navigation.bind('<<ListboxSelect>>',select_page)
        tabs.bind('<<NotebookTabChanged>>',sync_page)
        self.navigation=navigation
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
        ttk.Label(frame,text='Central de trabalho',style='Title.TLabel').pack(anchor='w',pady=(0,6))
        ttk.Label(frame,text='Complete seu perfil, organize documentos e prepare candidaturas.',style='Muted.TLabel',wraplength=650).pack(anchor='w',pady=(0,16))
        self.dashboard_text=tk.StringVar(value=self.dashboard_summary())
        self.reminder_text=tk.StringVar(value='Lembretes: atualização a cada minuto')
        stats=ttk.Frame(frame,style='Card.TFrame',padding=18); stats.pack(fill='x',pady=(0,16))
        ttk.Label(stats,text='Seu perfil',style='Card.TLabel',font=('Segoe UI',14,'bold')).pack(anchor='w')
        ttk.Label(stats,textvariable=self.dashboard_text,style='Card.TLabel').pack(anchor='w',pady=8)
        ttk.Label(stats,textvariable=self.reminder_text,style='Card.TLabel').pack(anchor='w')
        ttk.Button(stats,text='Completar meu perfil',style='Primary.TButton',command=lambda:self.goto('Identificação')).pack(anchor='w',pady=(12,0))
        cards=ttk.Frame(frame); cards.pack(fill='x')
        for i,(name,desc) in enumerate([('Documentos','Organize arquivos e extraia informações'),('Carreira IA','Prepare currículo e textos profissionais'),('Empregos','Revise oportunidades compatíveis'),('Produtividade','Organize tarefas e compromissos'),('Web','Simule e revise preenchimentos'),('Revisão de qualidade','Confira requisitos e pendências')]):
            card=ttk.Frame(cards,style='Card.TFrame',padding=14);card.grid(row=i//2,column=i%2,sticky='nsew',padx=5,pady=5)
            ttk.Label(card,text=name,style='Card.TLabel',font=('Segoe UI',12,'bold')).pack(anchor='w')
            ttk.Label(card,text=desc,style='Card.TLabel',wraplength=250).pack(anchor='w',pady=(5,10))
            if name=='Revisão de qualidade':
                from .quality_gui import quality_window
                action=lambda:quality_window(self)
            else:action=lambda n=name:self.goto(n)
            ttk.Button(card,text='Abrir',command=action).pack(anchor='w')
        cards.columnconfigure(0,weight=1);cards.columnconfigure(1,weight=1)
        ttk.Label(frame,text='Modo experimental • Navegação externa desativada • Use somente dados fictícios.',style='Muted.TLabel',wraplength=650).pack(anchor='w',pady=16)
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
        group=next((name for name,fields in CATALOG.items() if fields==items),'Meu perfil')
        ttk.Label(frame,text=group,style='Title.TLabel').pack(anchor='w')
        ttk.Label(frame,text='Preencha os campos que desejar. Revise e confirme em conjunto antes de salvar.',wraplength=650,style='Muted.TLabel').pack(anchor='w',pady=(4,12))
        footer=ttk.Frame(frame);footer.pack(side='bottom',fill='x',pady=(10,0))
        confirm=tk.BooleanVar(value=False)
        ttk.Checkbutton(footer,text='Confirmo os dados novos ou alterados deste formulário',variable=confirm).pack(anchor='w',pady=(0,8))
        area=ttk.Frame(frame);area.pack(fill='both',expand=True)
        canvas=tk.Canvas(area,background='#f1f5f9',highlightthickness=0)
        scrollbar=ttk.Scrollbar(area,orient='vertical',command=canvas.yview)
        canvas.configure(yscrollcommand=scrollbar.set);scrollbar.pack(side='right',fill='y');canvas.pack(side='left',fill='both',expand=True)
        form=ttk.Frame(canvas,padding=8);wid=canvas.create_window((0,0),window=form,anchor='nw')
        form.bind('<Configure>',lambda e:canvas.configure(scrollregion=canvas.bbox('all')))
        canvas.bind('<Configure>',lambda e:canvas.itemconfigure(wid,width=e.width))
        variables={};states={};baseline={}
        form.columnconfigure(0,weight=1)
        for i,(key,label) in enumerate(items):
            box=ttk.Frame(form,style='Card.TFrame',padding=12);box.grid(row=i,column=0,sticky='ew',pady=4)
            ttk.Label(box,text=label,style='Card.TLabel',font=('Segoe UI',10,'bold')).pack(anchor='w')
            var=tk.StringVar();variables[key]=var
            ttk.Entry(box,textvariable=var).pack(fill='x',pady=5)
            state=tk.StringVar();states[key]=state
            ttk.Label(box,textvariable=state,style='Card.TLabel').pack(anchor='w')
        def refresh():
            baseline.clear()
            for key,_ in items:
                f=deepcopy(self.profile.data['facts'].get(key,{}));baseline[key]=f
                variables[key].set(f.get('value',''))
                states[key].set(('Confirmado' if f.get('confirmed') else 'Pendente de confirmação')+' • '+f.get('source','') if f else 'Não preenchido')
            confirm.set(False)
        def apply():
            changes=[]
            for key,label in items:
                old=baseline[key];value=variables[key].get().strip()
                if value!=old.get('value','') or (confirm.get() and value and not old.get('confirmed')):
                    if self.profile.data['facts'].get(key,{})!=old:
                        messagebox.showerror('Perfil atualizado','Este campo foi alterado em outro módulo. Recarregue o formulário antes de continuar.',parent=self.root);return
                    changes.append((key,label,value,old))
            if not changes:
                self.status.set('Nenhuma alteração neste formulário.');return
            removed=[label for key,label,value,old in changes if not value and old]
            if removed and not messagebox.askyesno('Remover dados','Remover os campos esvaziados: '+', '.join(removed)+'?',parent=self.root):return
            try:
                staged=Profile(deepcopy(self.profile.data))
                for key,label,value,old in changes:
                    if not value:staged.delete_fact(key)
                    else:
                        source=old.get('source','Cadastro manual') if value==old.get('value') else 'Cadastro manual'
                        staged.set_fact(key,value,source,confirm.get())
                self.profile.data['facts'].clear();self.profile.data['facts'].update(staged.data['facts'])
                self.profile.data['history'][:]=staged.data['history']
            except (ValueError,TypeError) as exc:
                messagebox.showerror('Revise os dados',str(exc),parent=self.root);return
            self.changed();refresh();self.status.set('Formulário aplicado. Clique em Salvar cofre para persistir.')
        ttk.Button(footer,text='Aplicar formulário',style='Primary.TButton',command=apply).pack(side='left')
        ttk.Button(footer,text='Recarregar / descartar edição',command=lambda:refresh() if messagebox.askyesno('Recarregar','Descartar edições ainda não aplicadas?',parent=self.root) else None).pack(side='left',padx=8)
        self.form_drafts.append(lambda: any(variables[key].get().strip()!=baseline[key].get('value','') for key,_ in items) or (confirm.get() and any(variables[key].get().strip() and not baseline[key].get('confirmed') for key,_ in items)))
        refresh()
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
        actions=ttk.Frame(win,padding=8);actions.grid(row=len(labels)+1,columnspan=2,sticky='e')
        ttk.Button(actions,text='Cancelar',command=win.destroy).pack(side='left',padx=5)
        ttk.Button(actions,text='Aplicar',style='Primary.TButton',command=apply).pack(side='left')
        win.bind('<Escape>',lambda e:win.destroy())
        if entries:entries[0].focus_set()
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
        if any(check() for check in self.form_drafts):
            messagebox.showwarning('Formulários pendentes','Aplique ou descarte as edições nos formulários antes de sair.',parent=self.root);return False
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
        if any(check() for check in self.form_drafts):
            messagebox.showwarning('Formulários pendentes','Aplique os formulários editados antes de salvar o cofre.',parent=self.root);return False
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
