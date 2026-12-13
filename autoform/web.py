"""Experimental browser assistant. No automatic submission or login."""
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlsplit
from .semantic import Field, resolve, origin
from .profile import now

BLOCKED=('linkedin.com','indeed.com','indeed.com.br')
def allowed(url):
    u=urlsplit(url); o=origin(url); host=(u.hostname or '').rstrip('.')
    if not o or any(host==d or host.endswith('.'+d) for d in BLOCKED): raise ValueError('Plataforma restrita: use assistência externa.')
    if u.scheme!='https' and host not in ('localhost','127.0.0.1','::1'): raise ValueError('Use HTTPS ou formulário local de teste.')
    return o

SCAN=r'''e => {
 const labels=Array.from(e.labels||[]).map(l=>{const c=l.cloneNode(true);c.querySelectorAll('input,select,textarea,button').forEach(x=>x.remove());return c.textContent.trim()}).filter(Boolean);
 const aria=(e.getAttribute('aria-labelledby')||'').split(/\s+/).map(id=>e.getRootNode().getElementById(id)?.innerText||'').join(' ').trim();
 const section=e.closest('fieldset'); const legend=section?.querySelector('legend')?.innerText||'';
 const host=e.getRootNode().host; const hostContext=host?.getAttribute('aria-label')||'';
 const autocomplete=(e.getAttribute('autocomplete')||'').toLowerCase().split(/\s+/);
 const protectedContext=autocomplete.some(x=>['current-password','new-password','one-time-code'].includes(x)||x.startsWith('cc-'))?'codigo de seguranca':'';
 const context=[hostContext,legend,protectedContext].filter(Boolean).join(' | ');
 const t=e.tagName==='SELECT'?'select':e.tagName==='TEXTAREA'?'textarea':e.type;
 return {label:labels.join(' ')||aria||e.getAttribute('aria-label')||e.placeholder||e.name||'', context:context, type:t, max:e.maxLength>=0?e.maxLength:null, required:e.required, options:t==='select'?Array.from(e.options).filter(o=>!o.disabled&&o.value!=='').map(o=>o.text.trim()):[], multiple:!!e.multiple, accept:e.accept||'', value:t==='file'?'':e.value, checked:!!e.checked, name:e.name, id:e.id, pattern:e.pattern||'', min:e.min||'', maxValue:e.max||'', step:e.step||'', disabled:e.disabled||e.readOnly, formAction:e.form?.action||''};
}'''
@dataclass
class Entry:
    handle: object
    info: dict
    result: dict

class WebSession:
    def __init__(self,profile,url,*,headless=False,executable_path=None, fixture_html=None):
        from playwright.sync_api import sync_playwright
        self.fixture=fixture_html is not None;
        if urlsplit(url).hostname not in ("localhost","127.0.0.1","::1"): raise ValueError("Navegação externa desativada; somente origem local de teste.")
        if not self.fixture and urlsplit(url).hostname not in ('localhost','127.0.0.1','::1'): raise ValueError('Versão experimental: navegação externa desativada até auditoria de rede.')
        if not self.fixture: raise ValueError("Use apenas o formulário local integrado; navegação de rede desativada.")
        self.profile=profile; self.site=allowed(url); self.events=[]; self.entries=[]; self.diagnostics=[]
        self.pw=sync_playwright().start(); self.browser=None
        try:
            self.browser=self.pw.chromium.launch(headless=headless,executable_path=executable_path)
            self.context=self.browser.new_context(accept_downloads=False,service_workers='block',offline=True)
            self.context.route('**/*',self._route)
            self.context.route_web_socket('**/*',lambda ws: ws.close())
            self.page=self.context.new_page(); self.page.set_default_timeout(2500)
            if self.fixture: self.page.set_content(fixture_html)
            else: self.page.goto(url,wait_until='domcontentloaded',timeout=15000)
        except Exception:
            self.close(); raise
    def _route(self,route):
        route.abort()
    def _check(self):
        if self.fixture and self.page.url=='about:blank': return
        if allowed(self.page.url)!=self.site: raise ValueError('Origem alterada; operação interrompida.')
    def _frame_context(self,frame):
        # Only explicit, direct-child, fully sandboxed srcdoc fixtures.
        # Remote frames, nested frames and frames without stable unique IDs stay manual.
        if frame==self.page.main_frame: return ''
        if not self.fixture or frame.parent_frame!=self.page.main_frame or frame.url not in ('','about:srcdoc'): raise ValueError('Quadro não autorizado')
        owner=frame.frame_element()
        import re
        ident=owner.get_attribute('id') or ''
        if not re.fullmatch('[A-Za-z][A-Za-z0-9_-]{0,63}',ident) or not owner.is_visible() or self.page.locator('#'+ident).count()!=1 or not owner.evaluate("e=>e.tagName==='IFRAME' && e.hasAttribute('data-autoform-test') && e.hasAttribute('srcdoc') && !e.hasAttribute('src') && e.getAttribute('sandbox')==='' "):
            raise ValueError('Quadro não autorizado')
        if frame.evaluate('document.URL')!='about:srcdoc' or frame.evaluate('self.origin')!='null': raise ValueError('Quadro não autorizado')
        return 'iframe '+ident
    def _info(self,h):
        frame=h.owner_frame()
        if frame is None: raise ValueError('Campo desconectado')
        marker=self._frame_context(frame)
        i=h.evaluate(SCAN)
        if marker: i['context']=' | '.join(x for x in (marker,i['context']) if x)
        return i
    def scan(self):
        self._check(); self.entries=[]; inspected=0
        for frame in self.page.frames:
            try: self._frame_context(frame)
            except ValueError: continue
            for h in frame.locator('input, textarea, select').element_handles()[:300-inspected]:
                inspected+=1
                if not h.is_visible(): continue
                i=self._info(h); t=i['type']
                if i['disabled'] or t not in ('text','textarea','email','tel','number','date','select','checkbox','radio','file'): continue
                f=Field(i['label'],i['context'],self.site,t,i['max'],options=tuple(i['options']),required=i['required'])
                r=resolve(self.profile,f)
                if t in ('checkbox','radio','file') or i['multiple']: r={'status':'manual','reason':'seleção ou anexo exige escolha explícita'}
                elif i['value']: r={'status':'existente','reason':'valor existente preservado' if t!='select' else 'opção existente preservada'}
                self.entries.append(Entry(h,i,r))
            if inspected>=300: break
        return self.entries
    def _entry(self,index):
        self._check(); e=self.entries[index]; h=e.handle
        if not h.evaluate('e => e.isConnected') or not h.is_visible() or self._info(h)!=e.info: raise ValueError('Campo mudou; analise novamente.')
        action=e.info['formAction']
        local_fixture_action=self.fixture and (action=='about:blank' or (action=='about:srcdoc' and h.owner_frame()!=self.page.main_frame))
        if action and not local_fixture_action and allowed(action)!=self.site: raise ValueError('Destino do formulário não autorizado.')
        return e
    def _event(self,e,status):
        self.events.append({'label':e.info['label'][:200],'type':e.info['type'],'status':status,'at':now()})
    def apply(self,index,*,approved=False,choice=None,attachment=None,document_id=None):
        if not approved: raise ValueError('Aprovação explícita necessária.')
        e=self._entry(index)
        from .security import Permissions
        Permissions(self.profile).check(self.site,e.info,approved)
        h=e.handle; t=e.info['type']; previous=e.info['value']
        try:
            if t=='file':
                if bool(attachment)==bool(document_id): raise ValueError('Escolha exatamente um arquivo.')
                if document_id:
                    from .complex_forms import vault_attachment
                    name,blob=vault_attachment(self.profile,document_id,e.info['accept'])
                    p=Path(name)
                else:
                    from .safeio import regular_read
                    p=Path(attachment); blob=regular_read(p,10*1024*1024)
                if not 0<len(blob)<=10*1024*1024: raise ValueError('Arquivo inválido ou maior que 10 MB.')
                import mimetypes
                mime=mimetypes.guess_type(p.name)[0] or 'application/octet-stream'
                accept=[a.strip().lower() for a in e.info['accept'].split(',') if a.strip()]
                if accept and not any(a==p.suffix.lower() or a==mime or (a.endswith('/*') and mime.startswith(a[:-1])) for a in accept): raise ValueError('Formato não aceito.')
                h.set_input_files({'name':p.name,'mimeType':mime,'buffer':blob}); ok=h.evaluate('e => e.files.length===1')
            elif t in ('checkbox','radio'):
                if choice not in (True,False) or (t=='radio' and not choice): raise ValueError('Escolha explícita necessária.')
                h.set_checked(choice); ok=h.is_checked()==choice
            else:
                if e.result.get('status') not in ('sugerido','revisar') or 'value' not in e.result: raise ValueError('Sem sugestão confirmada para este campo.')
                f=Field(e.info['label'],e.info['context'],self.site,t,e.info['max'],options=tuple(e.info['options']),required=e.info['required'])
                if resolve(self.profile,f)!=e.result: raise ValueError('Perfil ou associação alterados; analise novamente.')
                v=e.result['value']
                if t=='select':
                    h.select_option(label=v); ok=h.evaluate('e => e.selectedOptions[0]?.text.trim()')==v
                else:
                    h.fill(v); ok=h.input_value()==v
            if not ok or not h.evaluate('e => e.validity.valid'):
                from .sites import diagnose
                self.diagnostics=diagnose(h.evaluate('e => Object.fromEntries(["valid","valueMissing","typeMismatch","patternMismatch","tooLong","tooShort","rangeUnderflow","rangeOverflow","stepMismatch","badInput","customError"].map(k=>[k,e.validity[k]]))'))
                raise ValueError('Valor não aceito ou alterado pelo site. '+ ' '.join(self.diagnostics))
            self._event(e,'validado_localmente'); return True
        except Exception:
            self._event(e,'falha_revisar')
            # Best effort rollback for text only, never blindly retry.
            if t in ('text','textarea','email','tel','number','date'):
                try:
                    if h.evaluate('e => e.isConnected'): h.fill(previous)
                except Exception: pass
            raise
    def map_form(self,form,*,approved=False):
        from .sites import SiteMemory
        return SiteMemory(self.profile).save(self.site,form,[e.info for e in self.scan()],approved=approved)
    def custom_options(self):
        self._check()
        return [{'label':h.get_attribute('aria-label') or '', 'handle':h} for h in self.page.get_by_role('combobox').element_handles() if h.is_visible() and h.evaluate("e=>e.tagName!=='SELECT' && e.getAttribute('role')==='combobox'")][:50]
    def choose_custom(self,handle,label,*,approved=False):
        if not approved: raise ValueError('Aprovação explícita necessária.')
        self._check()
        if not handle.is_visible() or handle.get_attribute('role')!='combobox': raise ValueError('Componente alterado.')
        from .security import Permissions
        Permissions(self.profile).check(self.site,{"label":handle.get_attribute("aria-label") or "","type":"custom_combobox","id":handle.get_attribute("id")},approved)
        handle.click()
        self._check()
        control=handle.get_attribute('aria-controls')
        if not control: raise ValueError('Lista sem associação ARIA; escolha manual.')
        import re
        if not re.fullmatch(r'[A-Za-z0-9_-]+',control): raise ValueError('Identificador não suportado.')
        options=self.page.locator('#'+control).get_by_role('option',name=label,exact=True)
        if options.count()!=1 or not options.first.is_visible(): raise ValueError('Opção ausente ou ambígua.')
        options.first.click()
        self._check()
        # Custom widgets have no universal validity contract.
        self.events.append({'type':'custom_combobox','status':'selecionado_revisar','at':now()})
        return 'selecionado_revisar'
    def report(self):
        r={'origin':self.site,'at':now(),'events':list(self.events),'submitted':False}
        self.profile.data.setdefault('web_reports',[]).append(r)
        self.profile.data['history'].append({'action':'web_report','key':self.site,'at':now()})
        return r
    def close(self):
        try:
            if self.browser:self.browser.close()
        finally:self.pw.stop()
