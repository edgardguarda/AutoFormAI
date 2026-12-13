"""Desktop entry point and a synthetic smoke for packaged installations."""
import sys
from autoform.gui import main

def smoke():
    import tkinter as tk
    import tempfile
    from pathlib import Path
    from autoform.gui import App
    from autoform.profile import Profile
    from autoform.backup import versioned,recover
    from autoform.career import generate,export
    from autoform import web_gui
    root=tk.Tk(); root.withdraw()
    try:
        app=App(root); root.update()
        with tempfile.TemporaryDirectory() as d:
            folder=Path(d); vault=folder/'synthetic.afa'; pw='senha de teste local 123'
            profile=Profile(); profile.set_fact('nome_completo','Pessoa Exemplo','Smoke fictício',True); profile.save(vault,pw)
            app.profile,app.path,app.password=profile,str(vault),pw;app.render();root.update()
            assert len(app.tabs.tabs())==17
            assert all((Path(web_gui.__file__).resolve().parents[1]/'examples'/name).is_file() for name in ('form.html','complex.html','contextual.html'))
            draft=generate(profile); export(draft,folder/'sample.pdf'); export(draft,folder/'sample.docx')
            assert (folder/'sample.pdf').stat().st_size>0 and (folder/'sample.docx').stat().st_size>0
            versioned(vault,folder/'backups',pw);recover(folder/'backups',folder/'recovered.afa',pw,approved=True)
            assert Profile.open(folder/'recovered.afa',pw).facts()['nome_completo'].value=='Pessoa Exemplo'
            app.lock(); root.update(); assert app.profile is None
    finally: root.destroy()

if __name__ == '__main__':
    if sys.argv[1:] == ['--smoke']: smoke()
    else: main()
