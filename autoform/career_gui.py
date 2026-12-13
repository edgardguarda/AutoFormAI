import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from .career import generate, analyze, adapt, archive, export, Draft, Line

def career_tab(app,frame):
    fields={}
    for label in ('Cargo da vaga','Empresa','Limite de caracteres (opcional)'):
        row=ttk.Frame(frame); row.pack(fill='x'); ttk.Label(row,text=label,width=30).pack(side='left'); e=ttk.Entry(row); e.pack(side='left',fill='x',expand=True); fields[label]=e
    ttk.Label(frame,text='Descrição da vaga (cole o texto)').pack(anchor='w')
    vacancy=tk.Text(frame,height=4,wrap='word'); vacancy.pack(fill='x')
    kind=tk.StringVar(value='curriculo'); ttk.Combobox(frame,textvariable=kind,values=('curriculo','carta','mensagem','resumo'),state='readonly').pack(anchor='w')
    output=tk.Text(frame,height=10,wrap='word',state='disabled'); output.pack(fill='both',expand=True)
    state={}
    def show(text): output.configure(state='normal'); output.delete('1.0','end'); output.insert('1.0',text); output.configure(state='disabled')
    def run():
        try:
            meta=dict(vacancy=vacancy.get('1.0','end-1c'),role=fields['Cargo da vaga'].get(),company=fields['Empresa'].get())
            d=generate(app.profile,kind.get(),**meta); lim=fields['Limite de caracteres (opcional)'].get(); shortened=False
            if lim:
                if kind.get()=='curriculo': raise ValueError('Limite de caracteres disponível apenas para carta, mensagem e resumo.')
                d,shortened=adapt(d,int(lim))
            state.clear(); state.update(draft=d,meta=meta); show(d.text)
            if shortened: messagebox.showwarning('Revisão','Linhas foram omitidas para respeitar o limite. Revise o conteúdo.')
        except Exception as e: state.clear(); messagebox.showerror('Erro',str(e))
    def save():
        if 'draft' not in state:return
        if state.get('historical'): messagebox.showinfo('Histórico','Esta versão já está arquivada. Gere uma nova versão para salvar novamente.'); return
        if not messagebox.askyesno('Confirmar','Você revisou o conteúdo e deseja salvar esta versão no cofre?'):return
        try: archive(app.profile,state['draft'],**state['meta']); app.changed()
        except Exception as e: messagebox.showerror('Erro',str(e))
    def out():
        if 'draft' not in state:return
        if not state.get('historical'):
            from .ai import audit_draft
            if not audit_draft(state['draft'],generate(app.profile,state['draft'].kind,**state['meta'])):
                messagebox.showerror('Revisão','Perfil alterado; gere novamente.');return
        if not messagebox.askyesno('Exportar','O arquivo exportado NÃO será criptografado. Confirma?'):return
        p=filedialog.asksaveasfilename(defaultextension='.pdf',filetypes=[('PDF','*.pdf'),('Word','*.docx'),('Texto','*.txt')]);
        if p:
            try: export(state['draft'],p,template=template.get())
            except Exception as e: messagebox.showerror('Erro',str(e))
    def analysis():
        import json
        messagebox.showinfo('Análise lexical',json.dumps(analyze(app.profile,vacancy.get('1.0','end-1c')),ensure_ascii=False,indent=2))
    def history():
        win=tk.Toplevel(app.root); win.title('Versões profissionais'); app.register_session_window(win); box=tk.Listbox(win,width=85); box.pack(fill='both',expand=True)
        items=app.profile.data.get('career_history',[])
        for r in items: box.insert('end',f"{r['at'][:19]} | {r['kind']} | {r['role']} | {r['company']}")
        def restore():
            if box.selection():
                r=items[box.selection()[0]]; state.clear(); state.update(historical=True,draft=Draft(r['kind'],tuple(Line(x['text'],tuple(x['refs'])) for x in r['lines'])),meta={k:r[k] for k in ('vacancy','role','company')}); show(r['text']); win.destroy()
        ttk.Button(win,text='Visualizar versão',command=restore).pack()
    template=tk.StringVar(value="classico")
    ttk.Label(frame,text="Modelo de exportação").pack(anchor="w")
    ttk.Combobox(frame,textvariable=template,values=("classico","compacto"),state="readonly").pack(anchor="w")
    bar=ttk.Frame(frame); bar.pack(fill='x')
    for label,fn in [('Gerar',run),('Analisar vaga',analysis),('Salvar versão',save),('Exportar',out),('Histórico',history)]: ttk.Button(bar,text=label,command=fn).pack(side='left',padx=2)
