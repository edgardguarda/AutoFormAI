import json
import tkinter as tk
from tkinter import ttk,messagebox
from .sites import REGISTRY,adapter,SiteMemory

def sites_tab(app,frame):
    ttk.Label(frame,text='Catálogo experimental — nenhuma plataforma externa homologada.').pack(anchor='w')
    tree=ttk.Treeview(frame,columns=('dominio','modo'),show='tree headings',height=8)
    tree.heading('#0',text='Plataforma');tree.heading('dominio',text='Domínios');tree.heading('modo',text='Modo')
    for name,domains in REGISTRY.items():tree.insert('','end',text=name,values=(', '.join(domains),adapter('https://'+domains[0])['mode']))
    tree.pack(fill='both',expand=True)
    url=ttk.Entry(frame);url.pack(fill='x');url.insert(0,'http://127.0.0.1:8000')
    form=ttk.Entry(frame);form.pack(fill='x');form.insert(0,'cadastro')
    output=tk.Text(frame,height=8,wrap='word');output.pack(fill='both',expand=True)
    def show():
        try:
            report=SiteMemory(app.profile).report(url.get(),form.get());output.delete('1.0','end');output.insert('end',json.dumps(report,ensure_ascii=False,indent=2))
        except Exception as exc:messagebox.showerror('Relatório',str(exc))
    ttk.Button(frame,text='Consultar relatório por origem e identificador',command=show).pack(anchor='w')
