// Local-only helpers. Results are drafts, never confirmed facts.
String confirmedValue(Map profile, String key) {
  final facts = profile['facts'];
  if (facts is! Map) return '';
  final fact = facts[key];
  return fact is Map && fact['confirmed'] == true && fact['value'] is String
      ? fact['value'] as String : '';
}
String resumeDraft(Map profile) {
  const sections = {'nome_completo':'Nome', 'cargo':'Objetivo', 'cidade':'Cidade',
    'resumo':'Resumo', 'competencias':'Competências', 'idiomas':'Idiomas'};
  return sections.entries.map((e) {
    final value = confirmedValue(profile,e.key);
    return value.isEmpty ? '' : '${e.value}: $value';
  }).where((s)=>s.isNotEmpty).join('\n');
}
String jobDraft(String description) {
  final value = description.trim();
  if(value.isEmpty || value.length > 19000) throw const FormatException('Vaga inválida');
  return 'VAGA PARA REVISÃO NO PC\n$value';
}

// Never converts text into facts, never sends information to another service.
List<String> appendDraft(List<String> current, String value) {
  final text=value.trim();
  if(text.isEmpty || text.length>20000) throw const FormatException('Rascunho inválido');
  if(current.contains(text)) return List<String>.from(current);
  if(current.length>=200) throw const FormatException('Limite de rascunhos');
  return [...current,text];
}
