"""Review panel; no automatic changes or network operations."""
import tkinter as tk
from tkinter import ttk, simpledialog, messagebox
from .quality import review_profile, document_duplicates, requirement_review, custom_field

def quality_window(app):
    if app.profile is None: return
    profile=app.profile
    win=tk.Toplevel(app.root); win.title('Revisão de qualidade local'); win.geometry('720x560'); app.register_session_window(win)
    ttk.Label(win,text='Revisão de dados e evidências — alterações exigem confirmação').pack(anchor='w',padx=10,pady=8)
    out=tk.Text(win,wrap='word',height=15); out.pack(fill='both',expand=True,padx=10)
    ttk.Label(win,text='Requisitos de vaga (um por linha):').pack(anchor='w',padx=10)
    entry=tk.Text(win,height=5); entry.pack(fill='x',padx=10)
    def show(lines):
        out.configure(state='normal'); out.delete('1.0','end'); out.insert('1.0','\n'.join(lines)); out.configure(state='disabled')
    def valid_session():
        if app.profile is not profile: win.destroy(); return False
        return True
    def review():
        if not valid_session(): return
        r=review_profile(profile); dup=document_duplicates(profile)
        show([f"Campos confirmados: {r['confirmed']}", 'Campos a revisar: '+', '.join(r['missing']),f"Documentos: {r['documents']}; grupos com texto igual após normalização: {len(dup)}",'Campos personalizados: '+', '.join(k[7:] for k in profile.data['facts'] if k.startswith('custom_')),'']+[f"{x['key']}: {x['issue']}" for x in r['findings']])
    def match():
        if not valid_session(): return
        try: rows=requirement_review(profile,[x.strip() for x in entry.get('1.0','end').splitlines() if x.strip()]); show(['Menção textual não comprova proficiência.']+[f"{x['requirement']}: {x['status']} ({len(x['refs'])} referências; {len(x['related'])} relacionadas)" for x in rows])
        except ValueError as e: show([str(e)])
    def custom():
        if not valid_session(): return
        k=simpledialog.askstring('Campo personalizado','Identificador sem espaços, ex.: objetivo_secundario',parent=win)
        if not k:return
        old=profile.data['facts'].get('custom_'+k,{})
        value=simpledialog.askstring('Campo personalizado','Valor (armazenamento local no cofre)',initialvalue=old.get('value',''),parent=win)
        if value is None:return
        source=simpledialog.askstring('Origem','Origem do valor',initialvalue=old.get('source','Cadastro manual'),parent=win)
        if source is None:return
        ok=messagebox.askyesnocancel('Confirmar','Valor correto? Não = manter não confirmado.',parent=win)
        if ok is None or not valid_session():return
        try:custom_field(profile,k,value,source,confirmed=ok); app.changed(); review()
        except ValueError as e:messagebox.showerror('Campo personalizado',str(e),parent=win)
    buttons=ttk.Frame(win); buttons.pack(fill='x',padx=10,pady=8)
    ttk.Button(buttons,text='Revisar perfil',command=review).pack(side='left')
    ttk.Button(buttons,text='Comparar requisitos',command=match).pack(side='left',padx=8)
    ttk.Button(buttons,text='Campo personalizado',command=custom).pack(side='left')
    review()
