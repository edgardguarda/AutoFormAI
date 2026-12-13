"""Teste de integração com Tk real; requer display. Não acessa contas ou sites."""
import tkinter as tk, tempfile
from pathlib import Path
from unittest.mock import patch
from autoform.gui import App
from autoform.profile import Profile

def main():
    root=tk.Tk()
    try:
        app=App(root); root.update()
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'perfil.afa'; pw='senha ficticia 123'; profile=Profile(); profile.save(p,pw)
            app.profile,app.path,app.password=profile,str(p),pw;app.render();root.update()
            assert len(app.tabs.tabs())==17
            app.goto('Empregos');root.update();assert app.tabs.tab(app.tabs.select(),'text')=='Empregos';assert app.nav.get()=='Empregos'
            profile.set_fact('nome_completo','Pessoa Exemplo','Teste',True);app.changed();assert '1 /' in app.dashboard_text.get()
            folder=Path(d)/'backups'
            with patch('autoform.gui.messagebox.askyesno',return_value=True),patch('autoform.gui.filedialog.askdirectory',return_value=str(folder)),patch('autoform.gui.messagebox.showinfo') as info:
                app.backup();assert info.called
            assert len(list(folder.glob('*.afa')))==1
            with patch('autoform.gui.filedialog.askdirectory',return_value=str(folder)),patch('autoform.gui.filedialog.asksaveasfilename',return_value=str(Path(d)/'recuperado.afa')),patch('autoform.gui.simpledialog.askstring',return_value=pw),patch('autoform.gui.messagebox.askyesno',return_value=True),patch('autoform.gui.messagebox.showinfo') as info:
                app.restore();assert info.called
            assert Profile.open(Path(d)/'recuperado.afa',pw).facts()['nome_completo'].value=='Pessoa Exemplo'
            from autoform.quality_gui import quality_window
            quality_window(app);root.update();assert len(app.session_windows)==1
            app.lock();root.update();assert app.profile is None and not app.session_windows
    finally: root.destroy()
    print('Smoke GUI: OK (17 abas, navegacao, indicador, backup, recuperacao, painel de qualidade, bloqueio e fechamento de janelas)')
if __name__=='__main__':main()
