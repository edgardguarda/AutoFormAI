import json
from .core import Fact,suggest
facts={'nome_completo':Fact('Pessoa Exemplo','perfil ficticio',True),'cidade':Fact('São Paulo','perfil ficticio',True),'nascimento':Fact('1990-05-15','perfil ficticio',True),'resumo':Fact('Experiência em atendimento e organização de documentos.','perfil ficticio',True)}
for label,opts in [('Nome completo',{}),('Full name',{}),('Nome',{}),('Nome',{'context':'Dados pessoais'}),('Quem é você?',{'context':'Apresentação profissional','max_length':20}),('Data de nascimento',{'date_format':'br'}),('CPF',{})]:
    print(label, json.dumps(suggest(label,facts,**opts),ensure_ascii=False))
