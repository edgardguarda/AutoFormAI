import tkinter as tk
from tkinter import ttk,filedialog,messagebox,simpledialog
from .documents import Documents, prepare_document
from concurrent.futures import ThreadPoolExecutor

def document_tab(app,frame):
    store=Documents(app.profile); profile=app.profile; pending=None
    executor=ThreadPoolExecutor(max_workers=1)
    tree=ttk.Treeview(frame,columns=('kind','method'),show='tree headings',height=5)
    tree.heading('#0',text='Documento'); tree.heading('kind',text='Classificação'); tree.heading('method',text='Leitura'); tree.pack(fill='x')
    text=tk.Text(frame,height=7,wrap='word'); text.pack(fill='both',expand=True)
    fields=ttk.Treeview(frame,columns=('value','state'),show='tree headings',height=5)
    fields.heading('#0',text='Campo'); fields.heading('value',text='Valor extraído'); fields.heading('state',text='Estado'); fields.pack(fill='both',expand=True)
    def selected(): return next((d for d in store.items if tree.selection() and d['id']==tree.selection()[0]),None)
    def display(event=None):
        d=selected(); text.config(state='normal'); text.delete('1.0','end'); fields.delete(*fields.get_children())
        if d:
            text.insert('1.0',d['text'] or 'Nenhum texto reconhecido. Verifique a qualidade do documento.')
            for i,p in enumerate(d['proposals']):
                old=app.profile.data['facts'].get(p['key']); state=p['status']
                if not p['valid']: state+=' / formato inválido'
                if old and old['value']!=p['value']: state+=' / divergência'
                fields.insert('','end',iid=str(i),text=p['key'],values=(p['value'],state))
        text.config(state='disabled')
    def refresh():
        tree.delete(*tree.get_children())
        for d in store.items: tree.insert('','end',iid=d['id'],text=d['name'],values=(d['kind'],d['method']))
    def add(perspective=False):
        nonlocal pending
        if pending is not None:return
        path=filedialog.askopenfilename(filetypes=[('Documentos','*.pdf *.docx *.txt *.jpg *.jpeg *.png *.webp *.tif *.tiff'),('Todos','*.*')])
        if not path or app.profile is not profile:return
        corners=None
        if perspective:
            raw=simpledialog.askstring('Perspectiva manual','Informe 8 coordenadas em pixels da imagem original (sem rotação EXIF): x,y do canto superior esquerdo, superior direito, inferior direito, inferior esquerdo; separadas por espaços ou vírgulas.',parent=frame)
            if raw is None:return
            try:
                values=[float(v) for v in raw.replace(',',' ').split()]
                if len(values)!=8:raise ValueError('Informe exatamente 8 números')
                corners=list(zip(values[::2],values[1::2]))
            except ValueError as e:messagebox.showerror('Perspectiva',str(e),parent=frame);return
        hashes=tuple(d['sha256'] for d in store.items); size=sum(d['size'] for d in store.items)
        pending=executor.submit(prepare_document,path,existing_hashes=hashes,existing_bytes=size,corners=corners)
        busy.set('Importando localmente…'); import_button.configure(state='disabled')
        def poll():
            nonlocal pending
            if not pending.done():frame.after(100,poll);return
            f=pending; pending=None; busy.set(''); import_button.configure(state='normal')
            if app.profile is not profile:return
            try:
                d=store.commit_prepared(f.result()); app.changed(); refresh(); tree.selection_set(d['id']); display()
            except Exception as e:messagebox.showerror('Importação',str(e),parent=frame)
        frame.after(100,poll)
    def destroyed(event):
        if event.widget is frame: executor.shutdown(wait=False,cancel_futures=True)
    frame.bind('<Destroy>',destroyed,add='+')
    def approve():
        d=selected()
        if not d or not fields.selection():return
        i=int(fields.selection()[0]); p=d['proposals'][i]
        value=simpledialog.askstring('Revisar dado',f"Confirme o valor verdadeiro para {p['key']}",initialvalue=p['value'])
        if value is None:return
        old=app.profile.data['facts'].get(p['key']); replace=bool(old and old['value']!=value.strip())
        if replace and not messagebox.askyesno('Divergência',f"Substituir valor existente: {old['value']}? O histórico será preservado."):return
        if not messagebox.askyesno('Confirmar','Você confirma que o valor está correto?'):return
        try: store.review(d,i,value,replace); app.changed(); app.render()
        except Exception as e: messagebox.showerror('Revisão',str(e))
    def export():
        d=selected()
        if not d:return
        if not messagebox.askyesno('Exportação','A cópia exportada ficará fora do cofre e sem criptografia. Continuar?'):return
        path=filedialog.asksaveasfilename(initialfile=d['name'])
        if path:
            try: store.export(d,path)
            except Exception as e: messagebox.showerror('Exportação',str(e))
    buttons=ttk.Frame(frame); buttons.pack(fill='x')
    busy=tk.StringVar(); ttk.Label(buttons,textvariable=busy).pack(side='right')
    import_button=ttk.Button(buttons,text='Importar',command=add);import_button.pack(side='left',padx=4,pady=5)
    for label,fn in [('Importar com perspectiva',lambda:add(True)),('Revisar e aprovar campo',approve),('Exportar original',export)]: ttk.Button(buttons,text=label,command=fn).pack(side='left',padx=4,pady=5)
    tree.bind('<<TreeviewSelect>>',display); refresh()
