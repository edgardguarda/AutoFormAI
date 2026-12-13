import 'dart:convert';
import 'dart:math';
import 'dart:typed_data';
import 'package:cryptography/cryptography.dart';

const magic = [65,70,83,49];
const limit = 64*1024*1024;
List<int> randomBytes(int n) { final r=Random.secure(); return List.generate(n, (_) => r.nextInt(256)); }
Future<SecretKey> derive(String password,List<int> salt) async {
  if(password.runes.length<12) throw FormatException('Senha com mínimo de 12 caracteres');
  return Pbkdf2(macAlgorithm:Hmac.sha256(),iterations:600000,bits:256).deriveKey(secretKey:SecretKey(utf8.encode(password)),nonce:salt);
}
Future<Map<String,dynamic>> decodePacket(Uint8List b,String password) async {
  if(b.length<48 || b.length>limit || !List.generate(4,(i)=>b[i]==magic[i]).every((v)=>v)) throw FormatException('Pacote inválido');
  final key=await derive(password,b.sublist(4,20));
  final box=SecretBox(b.sublist(32,b.length-16),nonce:b.sublist(20,32),mac:Mac(b.sublist(b.length-16)));
  final raw=await AesGcm.with256bits().decrypt(box,secretKey:key,aad:magic);
  final result=jsonDecode(utf8.decode(raw)) as Map<String,dynamic>;
  if(result['version'] is! int || result['version']!=1 || result['base'] is! String || result['profile'] is! Map || result['profile']['schema'] is! int || result['profile']['schema']!=1 || result['profile']['facts'] is! Map || result['profile']['records'] is! Map || result['profile']['history'] is! List) throw FormatException('Formato não suportado');
  final paired=result.containsKey('pairing');
  final keys={'version','base','profile',if(paired) 'pairing'};
  final hex=RegExp(r'^[0-9a-f]{64}$');
  if(result.keys.toSet().difference(keys).isNotEmpty || !hex.hasMatch(result['base']) || (paired && (result['pairing'] is! String || !hex.hasMatch(result['pairing'])))) throw FormatException('Identificador inválido');
  if(paired) validateSelectiveProfile(result['profile'] as Map);
  final drafts=result['profile']['mobile_drafts'];
  if((result['profile'] as Map).containsKey('mobile_drafts') && (drafts is! List || drafts.length>200 || drafts.any((x)=>x is! String || x.trim().isEmpty || x.length>20000))) throw FormatException('Rascunhos inválidos');
  return result;
}
Future<Uint8List> encodePacket(Map<String,dynamic> packet,String password) async {
  final salt=randomBytes(16), nonce=randomBytes(12), raw=utf8.encode(jsonEncode(packet));
  if(raw.length>limit-48) throw FormatException('Pacote grande demais');
  final box=await AesGcm.with256bits().encrypt(raw,secretKey:await derive(password,salt),nonce:nonce,aad:magic);
  return Uint8List.fromList([...magic,...salt,...nonce,...box.cipherText,...box.mac.bytes]);
}

// Match desktop selective scope. Full snapshots still require their own review.
void validateSelectiveProfile(Map p) {
  const allowedFields={'nome_completo','primeiro_nome','sobrenome','email','telefone','cidade','estado','cargo','competencias','idiomas','resumo','disponibilidade'};
  const allowedKeys={'schema','facts','records','history','mobile_drafts'};
  final facts=p['facts'], records=p['records'], history=p['history'];
  if(p['schema'] is! int || p['schema']!=1 || p.keys.any((k)=>!allowedKeys.contains(k)) || facts is! Map || records is! Map || history is! List || history.isNotEmpty) {
    throw const FormatException('Perfil seletivo inválido');
  }
  const categories={'experiencias','formacao','certificados'};
  if(records.length!=categories.length || records.keys.any((k)=>!categories.contains(k)) || records.values.any((v)=>v is! List || v.isNotEmpty)) throw const FormatException('Registros não permitidos');
  for(final e in facts.entries) {
    final v=e.value;
    if(!allowedFields.contains(e.key) || v is! Map || v.length!=3 || v.keys.any((k)=>!{'value','confirmed','source'}.contains(k)) || v['value'] is! String || (v['value'] as String).trim().isEmpty || v['confirmed']!=true || v['source']!='Perfil confirmado no PC') throw const FormatException('Campo seletivo inválido');
  }
}
