"""Perfil estruturado, com histórico dentro do cofre autenticado."""
from datetime import datetime, timezone, date
from uuid import uuid4
from .core import Fact, valid
from .vault import load, save

CATALOG = {
 'Identificação': [('nome_completo','Nome completo'),('primeiro_nome','Primeiro nome'),('sobrenome','Sobrenome'),('cpf','CPF'),('nascimento','Nascimento (AAAA-MM-DD)')],
 'Contato e endereço': [('email','E-mail'),('telefone','Telefone'),('cep','CEP'),('endereco','Endereço completo'),('cidade','Cidade'),('estado','Estado'),('linkedin','URL LinkedIn')],
 'Carreira': [('cargo','Cargo desejado'),('salario','Pretensão salarial'),('resumo','Resumo profissional'),('competencias','Competências'),('idiomas','Idiomas'),('disponibilidade','Disponibilidade'),('modalidade','Modalidade desejada'),('tipo_contrato','Tipo de contrato desejado'),('jornada','Jornada desejada'),('mobilidade','Preferência de deslocamento')],
}
RECORDS={'experiencias':('Empresa','Cargo','Início','Fim','Atividades'), 'formacao':('Instituição','Curso','Início','Fim','Detalhes'), 'certificados':('Instituição','Certificado','Emissão','Validade','Detalhes')}

def now(): return datetime.now(timezone.utc).isoformat()

def empty(): return {'schema':1,'facts':{},'records':{k:[] for k in RECORDS},'history':[]}

class Profile:
    def __init__(self,data=None):
        self.data=empty() if data is None else data
        if not isinstance(self.data,dict) or type(self.data.get('schema')) is not int or self.data.get('schema')!=1: raise ValueError('Versão de perfil não suportada')
        if not isinstance(self.data.get('facts'),dict) or not isinstance(self.data.get('records'),dict) or not isinstance(self.data.get('history'),list): raise ValueError('Estrutura de perfil inválida')
        for k,v in self.data['facts'].items():
            if not isinstance(k,str) or not isinstance(v,dict) or not isinstance(v.get('value'),str) or not isinstance(v.get('source'),str) or type(v.get('confirmed')) is not bool: raise ValueError('Fato inválido')
            if v['confirmed'] and (not v['source'].strip() or not v['value'].strip() or not valid(k,v['value'])): raise ValueError('Fato confirmado inválido')
        for h in self.data['history']:
            if not isinstance(h,dict) or not all(isinstance(h.get(k),str) for k in ('at','action','key')): raise ValueError('Histórico inválido')
        for k in RECORDS:
            rows=self.data['records'].get(k)
            if not isinstance(rows,list): raise ValueError('Registros inválidos')
            ids=set()
            for r in rows:
                if not isinstance(r,dict) or not isinstance(r.get('id'),str) or r['id'] in ids or not isinstance(r.get('values'),list) or len(r['values'])!=5 or not all(isinstance(v,str) for v in r['values']) or not isinstance(r.get('source'),str) or type(r.get('confirmed')) is not bool: raise ValueError('Registro inválido')
                if r['confirmed']:
                    if not r['source'].strip() or not all(v.strip() for v in r['values'][:2]): raise ValueError('Registro confirmado incompleto')
                    dates=[date.fromisoformat(v) if v else None for v in r['values'][2:4]]
                    if all(dates) and dates[0]>dates[1]: raise ValueError('Período inválido')
                ids.add(r['id'])
    def set_fact(self,key,value,source,confirmed=False):
        value=value.strip(); source=source.strip()
        if not value or not source: raise ValueError('Informe valor e origem')
        if confirmed and not valid(key,value): raise ValueError('Valor inválido para '+key)
        old=self.data['facts'].get(key)
        entry=dict(value=value,source=source,confirmed=bool(confirmed),updated=now())
        self.data['facts'][key]=entry
        self.data['history'].append(dict(action='fact',key=key,previous=old,at=now()))
    def delete_fact(self,key):
        if key in self.data['facts']:
            self.data['history'].append(dict(action='delete',key=key,previous=self.data['facts'].pop(key),at=now()))
    def facts(self): return {k:Fact(v['value'],v['source'],v['confirmed']) for k,v in self.data['facts'].items()}
    def add_record(self,kind,values,source,confirmed=False,record_id=None):
        if kind not in RECORDS or len(values)!=5 or not all(str(v).strip() for v in values[:2]) or not source.strip(): raise ValueError('Informe os dois primeiros campos e a origem')
        values=[str(v).strip() for v in values]
        dates=[date.fromisoformat(v) if v else None for v in values[2:4]]
        if all(dates) and dates[0]>dates[1]: raise ValueError('Data final anterior à inicial')
        records=self.data['records'][kind]
        previous=next((r for r in records if r['id']==record_id),None)
        if record_id and previous is None: raise ValueError('Registro inexistente')
        item=dict(id=record_id or str(uuid4()),values=values,source=source.strip(),confirmed=bool(confirmed),updated=now())
        if previous: records[records.index(previous)]=item
        else: records.append(item)
        self.data['history'].append(dict(action='record',key=kind,previous=previous,at=now()))
        return item['id']
    def delete_record(self,kind,record_id):
        records=self.data['records'][kind]
        previous=next(r for r in records if r['id']==record_id)
        records.remove(previous); self.data['history'].append(dict(action='delete_record',key=kind,previous=previous,at=now()))
    @classmethod
    def open(cls,path,password):
        from .vault import read_bounded,decode
        from .security import revision
        from pathlib import Path
        blob=read_bounded(path); obj=cls(decode(blob,password)); obj._revision=revision(blob); obj._path=Path(path).resolve(); return obj
    def save(self,path,password):
        from pathlib import Path
        if Path(path).is_symlink(): raise ValueError("Link simbólico não permitido")
        target=Path(path).parent.resolve()/Path(path).name
        expected=getattr(self,"_revision",None) if getattr(self,"_path",None)==target else None
        Profile(self.data)
        self._revision=save(target,password,self.data,expected=expected); self._path=target
