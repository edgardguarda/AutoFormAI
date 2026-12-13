import 'package:flutter_test/flutter_test.dart';
import 'package:autoform_mobile/assistant.dart';
void main(){
 test('only confirmed professional facts',(){
  final p={'facts':{'cargo':{'confirmed':true,'value':'Analista'},'resumo':{'confirmed':false,'value':'Inventado'},'cpf':{'confirmed':true,'value':'segredo'}}};
  expect(resumeDraft(p),'Objetivo: Analista');
 });
 test('draft deduplication and validation',(){expect(appendDraft(['Teste'],' Teste '),['Teste']);expect(appendDraft([], 'Texto'),['Texto']);expect(()=>appendDraft([], ' '),throwsFormatException);});
 test('job text is a draft',(){expect(jobDraft('Analista'),'VAGA PARA REVISÃO NO PC\nAnalista');expect(()=>jobDraft(' '),throwsFormatException);});
}
