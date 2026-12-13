import tkinter as tk
from tkinter import ttk,messagebox,simpledialog,filedialog
from .jobs import Jobs,STATES

def jobs_tab(app,frame):
    store=Jobs(app.profile)
    ttk.Label(frame,text='Central de empregos — importação autorizada e busca local; sem envio automático.').pack(anchor='w')
    filters=ttk.Frame(frame);filters.pack(fill='x')
    entries=[]
    for label in ('Busca','Local','Modalidade','Salário mín. BRL'):
        ttk.Label(filters,text=label).pack(side='left'); e=ttk.Entry(filters,width=14);e.pack(side='left',fill='x',expand=True);entries.append(e)
    query,location,mode,salary=entries; summary=ttk.Label(frame);summary.pack(anchor='w')
    options=ttk.Frame(frame); options.pack(fill='x'); status_filter=tk.StringVar(value='Todas'); related=tk.BooleanVar(value=False)
    ttk.Label(options,text='Situação:').pack(side='left'); ttk.Combobox(options,textvariable=status_filter,values=('Todas',*STATES),state='readonly',width=15).pack(side='left')
    ttk.Checkbutton(options,text='Incluir equivalências de vocabulário',variable=related).pack(side='left')
    preview={}
    tree=ttk.Treeview(frame,columns=('company','status','score'),show='tree headings',height=7)
    tree.heading('#0',text='Cargo');tree.heading('company',text='Empresa');tree.heading('status',text='Situação');tree.heading('score',text='Cobertura lexical');tree.pack(fill='both',expand=True)
    output=tk.Text(frame,height=7,wrap='word');output.pack(fill='both',expand=True)
    def show(text):output.delete('1.0','end');output.insert('end',text)
    def refresh():
        selection=tree.selection();tree.delete(*tree.get_children())
        for r in store.search(query.get(),location.get(),mode.get(),float(salary.get()) if salary.get() else None,status=None if status_filter.get()=='Todas' else status_filter.get(),related=related.get()):
            j=r['job'];tree.insert('','end',iid=j['id'],text=j['role'],values=(j['company'],j['status'],r['analysis']['coverage']))
        if selection and tree.exists(selection[0]):tree.selection_set(selection[0])
        summary.configure(text=str(store.report()))
    def selected():
        if not tree.selection():raise ValueError('Selecione uma vaga')
        return tree.selection()[0]
    def guard(fn):
        def run():
            try:fn();refresh()
            except Exception as e:messagebox.showerror('Empregos',str(e))
        return run
    def add():
        fields={}
        for k,l in [('role','Cargo'),('company','Empresa'),('url','URL HTTPS'),('description','Descrição'),('location','Local'),('mode','Modalidade'),('salary','Salário mensal BRL (opcional)'),('source','Fonte')]:
            v=simpledialog.askstring('Nova vaga',l)
            if v is None:return
            fields[k]=v
        if messagebox.askyesno('Autorização','Você tem autorização para utilizar estas informações?'):
            store.add(**fields,authorized=True);app.changed()
    def imp():
        p=filedialog.askopenfilename(filetypes=[('CSV','*.csv')]);
        if p and messagebox.askyesno('Autorização','A fonte permite esta importação?'):store.import_csv(p,authorized=True);app.changed()
    def feed():
        from .connectors import fetch, ingest
        provider=simpledialog.askstring('Fonte pública','Greenhouse, Lever ou Ashby (nome exato)')
        if not provider:return
        board=simpledialog.askstring('Fonte pública','Identificador público da empresa (slug)')
        if not board:return
        company=simpledialog.askstring('Fonte pública','Nome da empresa (confira a correspondência)')
        if not company:return
        if messagebox.askyesno('Autorização','Confirma consulta GET e importação desta fonte? Nenhum dado do perfil será enviado.'):
            n=ingest(app.profile,provider,fetch(provider,board,authorized=True),company,authorized=True);app.changed();show(f'{n} vagas importadas.')
    ttk.Button(frame,text='Consultar API pública',command=guard(feed)).pack(anchor='w')
    def details():
        import json
        j=store.get(selected());r=next(x for x in store.search() if x['job']['id']==j['id']);show(json.dumps(r,ensure_ascii=False,indent=2)+'\nPossíveis duplicatas: '+str(store.duplicates(j['id'])))
    def prepare():
        id=selected(); drafts=tuple(store.draft(id,k) for k in ('curriculo','carta')); preview.clear();preview.update(id=id,drafts=drafts);show('\n\n'.join(d.text for d in drafts))
    def archive():
        id=selected(); drafts=tuple(store.draft(id,k) for k in ('curriculo','carta'))
        if preview.get('id')!=id or preview.get('drafts')!=drafts:raise ValueError('Gere e revise a prévia desta vaga primeiro.')
        show('\n\n'.join(d.text for d in drafts))
        if messagebox.askyesno('Revisão','Confirma que revisou previamente os documentos desta vaga?'):store.prepare(id,approved=True);app.changed();preview.clear()
    def status():
        id=selected();v=simpledialog.askstring('Situação','Opções: '+', '.join(sorted(STATES[store.get(id)['status']])))
        if v and messagebox.askyesno('Confirmar','Registrar situação informada manualmente?'):store.transition(id,v,confirmed=True);app.changed()
    def interview():
        id=selected();v=simpledialog.askstring('Entrevista','Data ISO com fuso, ex. 2027-01-15T09:00:00-03:00')
        if v:
            d=simpledialog.askstring('Entrevista','Detalhes')
            if d is not None:store.interview(id,v,d);app.changed()
    def task():
        id=selected(); title=simpledialog.askstring('Pendência','Descrição')
        if not title:return
        due=simpledialog.askstring('Prazo','ISO com fuso (opcional)')
        if due is None:return
        store.add_task(id,title,due or None);app.changed()
    def complete():
        id=selected(); tasks=[t for t in store.get(id).get('tasks',[]) if not t['done']]
        if not tasks:raise ValueError('Sem pendências abertas')
        n=simpledialog.askinteger('Concluir','\n'.join(f'{i+1}: {t["title"]}' for i,t in enumerate(tasks)),minvalue=1,maxvalue=len(tasks))
        if n is not None:store.complete_task(id,tasks[n-1]['id']);app.changed()
    def web():
        target=store.web_target(selected())
        if target['policy']['mode']=='assistance_only':
            show('Assistência externa: use os documentos preparados e acesse manualmente '+target['url']);return
        if messagebox.askyesno('Preparar Web','Transferir apenas o endereço para a aba Web? Nenhuma navegação será iniciada.'):
            app.web_url_entry.delete(0,'end');app.web_url_entry.insert(0,target['url']);app.tabs.select(app.web_tab_frame)
    def export():
        if messagebox.askyesno('Exportar','Relatório JSON sem criptografia. Confirma?'):
            p=filedialog.asksaveasfilename(defaultextension='.json')
            if p:store.export(p)
    for group in [[('Buscar',refresh),('Nova vaga',add),('Importar CSV',imp),('Detalhes',details),('Prévia',prepare)],[('Arquivar documentos',archive),('Situação',status),('Entrevista',interview),('Exportar',export)],[('Nova pendência',task),('Concluir pendência',complete),('Preparar formulário',web)]]:
        bar=ttk.Frame(frame);bar.pack(fill='x')
        for label,fn in group:ttk.Button(bar,text=label,command=guard(fn)).pack(side='left',padx=2)
    refresh()
