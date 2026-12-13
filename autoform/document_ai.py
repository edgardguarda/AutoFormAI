"""Local evidence retrieval. Document excerpts are unverified and never become facts automatically."""
import re, hashlib
from collections import OrderedDict
from .ai import lexical_embedding, cosine
from .career import generate, Draft, Line, adapt, analyze
from .documents import proposals
from .quality import concepts

class DocumentIndex:
    def __init__(self, profile):
        self.items=[]; self.cache=OrderedDict(); self.provider=None
        for doc in profile.data.get('documents', [])[:100]:
            for i,line in enumerate(doc.get('text','')[:200000].splitlines(),1):
                for offset in range(0,len(line),600):
                    raw=line[offset:offset+600]
                    excerpt=raw.strip()
                    start=offset+len(raw)-len(raw.lstrip())
                    if excerpt: self.items.append((doc['id'],i,start,excerpt,lexical_embedding(excerpt),concepts(excerpt)))
                    if len(self.items)>=5000: return
    def search(self, query, limit=8, *, provider=None, consent=False):
        if type(limit) is not int or not isinstance(query,str) or not 1<=limit<=30 or not query.strip() or len(query)>12000: raise ValueError('Limites de pesquisa')
        if provider is not None and consent is not True: raise ValueError('Embeddings externos exigem consentimento específico')
        q=lexical_embedding(query); qc=concepts(query)
        # Prefilter locally; never transmit the full document collection.
        ranked=sorted(((max(cosine(q,x[4]), 0.35 * len(qc & x[5])/len(qc) if qc else 0),x) for x in self.items),key=lambda x:-x[0])[:min(30,limit*3)]
        if provider is not None:
            if provider is not self.provider: self.cache.clear(); self.provider=provider
            def emb(text):
                if text not in self.cache:
                    vector=provider.embed(text); cosine(vector,vector)
                    self.cache[text]=vector
                    if len(self.cache)>64: self.cache.popitem(last=False)
                return self.cache[text]
            v=emb(query) if any(score>0 for score,_ in ranked) else None; ranked=sorted(((cosine(v,emb(x[3])),x) for score,x in ranked if score>0),key=lambda x:-x[0])
        return [dict(document_id=x[0],line=x[1],offset=x[2],text=x[3],excerpt_sha256=hashlib.sha256(x[3].encode()).hexdigest(),score=s,verified=False) for s,x in ranked[:limit] if s>0]
    def clear(self): self.cache.clear(); self.items.clear(); self.provider=None

def structured(text):
    if len(text)>200000: raise ValueError('Texto muito grande')
    return proposals(text)

def verified_writer(profile, kind, vacancy='', provider=None, *, limit=None):
    """Model can reorder exact confirmed lines; no free factual prose."""
    baseline=generate(profile,kind,vacancy)
    if kind=='curriculo' or provider is None: result=baseline
    else:
        eligible={str(i):l for i,l in enumerate(baseline.lines) if l.refs and all(r.startswith('record:experiencias:') or r in ('fact:resumo','fact:competencias','fact:idiomas') for r in l.refs)}
        # Only opaque IDs and local relevance scores leave this function, not profile values.
        candidates=[(k,str(len(lexical_embedding(v.text).keys() & lexical_embedding(vacancy).keys()))) for k,v in eligible.items()]
        try:
            response=provider.choose('Ordenar IDs por relevância numérica',{'candidates':candidates})
            ids=response['ids']
            if set(response)!={'ids'} or not isinstance(ids,list) or any(type(k) is not str or k not in eligible for k in ids) or len(ids)!=len(set(ids)): raise ValueError('Resposta inválida')
            order=ids+[k for k in eligible if k not in ids]; lines=list(baseline.lines)
            for slot,k in zip(eligible,order): lines[int(slot)]=eligible[k]
            result=Draft(kind,tuple(lines))
        except Exception: result=baseline
    if limit is not None: result,_=adapt(result,limit)
    from .ai import audit_draft
    if not audit_draft(result,baseline): raise ValueError('Auditoria falhou')
    return result

def ats_report(profile,vacancy):
    result=analyze(profile,vacancy)
    result['format_guidance']='Use uma coluna, títulos convencionais e texto selecionável; não é pontuação de um ATS real.'
    return result


def verify_excerpt(profile, result):
    """Check exact current text and digest, not factual truth or authenticity."""
    try:
        docs=[d for d in profile.data.get('documents',[]) if d['id']==result['document_id']]
        line, offset, text=result['line'],result['offset'],result['text']
        if len(docs)!=1 or type(line) is not int or type(offset) is not int or line<1 or offset<0 or not isinstance(text,str) or not text or len(text)>600: return False
        source=docs[0]['text'][:200000].splitlines()[line-1]
        return source[offset:offset+len(text)]==text and hashlib.sha256(text.encode()).hexdigest()==result['excerpt_sha256']
    except (KeyError,IndexError,TypeError,AttributeError,UnicodeError): return False
