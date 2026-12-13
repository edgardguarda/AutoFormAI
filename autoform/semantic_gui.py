import tkinter as tk
from tkinter import ttk,messagebox
import json
from .semantic import Field, resolve, learn, audit, KEYS, forget

def semantic_tab(app,frame):
    entries={}
    for name in ('Pergunta','Contexto','URL do site (opcional)','Limite','Opções (separadas por |)'):
        row=ttk.Frame(frame);row.pack(fill='x',pady=2);ttk.Label(row,text=name,width=30).pack(side='left');e=ttk.Entry(row);e.pack(side='left',fill='x',expand=True);entries[name]=e
    row=ttk.Frame(frame);row.pack(fill='x');typ=ttk.Combobox(row,values=['text','textarea','date','select','radio','checkbox','file','number','email','tel'],state='readonly',width=12);typ.set('text');typ.pack(side='left');fmt=ttk.Combobox(row,values=['iso','br','us'],state='readonly',width=8);fmt.set('iso');fmt.pack(side='left');key=ttk.Combobox(row,values=sorted(KEYS),state='readonly');key.pack(side='right')
    out=tk.Text(frame,height=7,wrap='word');out.pack(fill='both',expand=True)
    def field():
        a,b,c,d,e=[v.get() for v in entries.values()];return Field(a,b,c,typ.get(),int(d) if d else None,fmt.get(),tuple(x.strip() for x in e.split('|') if x.strip()))
    def show(fn):
        try:r=fn();out.delete('1.0','end');out.insert('1.0',json.dumps(r,ensure_ascii=False,indent=2))
        except Exception as exc:messagebox.showerror('Erro',str(exc))
    def remember():
        f=field()
        if not messagebox.askyesno('Confirmar associação',f'Associar {f.label} a {key.get()} neste site?'):return {'status':'cancelado'}
        learn(app.profile,f,key.get());app.changed();return resolve(app.profile,f)
    def revoke():
        if not messagebox.askyesno('Revogar','Remover a associação exata deste campo e site?'):return {'status':'cancelado'}
        n=forget(app.profile,field(),approved=True)
        if n: app.changed()
        return {'removidas':n}
    row=ttk.Frame(frame);row.pack(fill='x')
    for text,fn in [('Revogar associação',revoke),('Interpretar',lambda:resolve(app.profile,field())),('Memorizar associação',remember),('Auditar perfil',lambda:audit(app.profile))]:ttk.Button(row,text=text,command=lambda fn=fn:show(fn)).pack(side='left',padx=3)
