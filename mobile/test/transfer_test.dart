import 'dart:convert';
import 'dart:io';
import 'package:flutter_test/flutter_test.dart';
import 'package:autoform_mobile/transfer.dart';

void main() {
  final p = {'version': 1, 'base': List.filled(64, 'a').join(), 'profile': {'schema': 1, 'facts': {}, 'records': {}, 'history': []}};
  test('roundtrip AFS1', () async {
    final b = await encodePacket(p, 'senha de teste longa');
    expect(await decodePacket(b, 'senha de teste longa'), p);
  });
  test('reject malformed base', () async {
    final b = await encodePacket({...p, 'base': 'test'}, 'senha de teste longa');
    await expectLater(decodePacket(b, 'senha de teste longa'), throwsFormatException);
  });
  test('selective scope rejects extra records', () {
    final profile={'schema':1,'facts':{},'records':{'experiencias':[],'formacao':[],'certificados':[]},'history':[]};
    expect(()=>validateSelectiveProfile(profile),returnsNormally);
    expect(()=>validateSelectiveProfile({...profile,'documents':[]}),throwsFormatException);
    expect(()=>validateSelectiveProfile({...profile,'facts':{'cpf':{'value':'123','confirmed':true,'source':'Perfil confirmado no PC'}}}),throwsFormatException);
  });
  test('decode Python AFS1 synthetic vector', () async {
    final fixture=jsonDecode(File('test/fixtures/afs1_python_vector.json').readAsStringSync()) as Map;
    expect(await decodePacket(base64Decode(fixture['encoded'] as String),fixture['password'] as String),fixture['packet']);
  });
}
