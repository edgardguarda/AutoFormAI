import 'dart:async';
import 'package:flutter/services.dart';
import 'dart:io';
import 'dart:typed_data';
import 'package:flutter/material.dart';
import 'package:file_picker/file_picker.dart';
import 'package:image_picker/image_picker.dart';
import 'package:google_mlkit_text_recognition/google_mlkit_text_recognition.dart';
import 'package:share_plus/share_plus.dart';
import 'package:local_auth/local_auth.dart';
import 'package:path_provider/path_provider.dart';
import 'transfer.dart';
import 'assistant.dart';
void main()=>runApp(MaterialApp(theme:ThemeData(useMaterial3:true,colorSchemeSeed:Colors.indigo),home:const Home()));
class Home extends StatefulWidget { const Home({super.key}); @override State<Home> createState()=>_Home(); }
class _Home extends State<Home> with WidgetsBindingObserver {
  Map<String,dynamic>? packet; final pass=TextEditingController(); final draft=TextEditingController(); final form=GlobalKey<FormState>(); bool busy=false; Timer? idle; int epoch=0; bool dirty=false;
  static const native=MethodChannel('br.autoform/security');
  void touch(){idle?.cancel(); if(packet!=null)idle=Timer(const Duration(minutes:3),lock);}
  Future<void> store() async {if(!Platform.isAndroid)return; final e=epoch; final bytes=await encodePacket(packet!,pass.text); if(!mounted||e!=epoch)return; await native.invokeMethod('save',bytes); if(mounted&&e==epoch)setState(()=>dirty=false);}
  Future<void> restore() async {if(!Platform.isAndroid)return; final e=epoch; final bytes=await native.invokeMethod<Uint8List>('load'); if(bytes==null)return; if(!mounted||e!=epoch)return; final p=await decodePacket(bytes,pass.text); if(mounted&&e==epoch){setState(()=>packet=p);touch();}}

  @override void initState(){super.initState(); WidgetsBinding.instance.addObserver(this);}
  @override void dispose(){WidgetsBinding.instance.removeObserver(this);idle?.cancel();pass.dispose();draft.dispose();super.dispose();}
  void lock(){dirty=false;epoch++;idle?.cancel();packet=null;pass.clear();draft.clear();if(mounted)setState((){});}
  @override void didChangeAppLifecycleState(AppLifecycleState state){if(state==AppLifecycleState.detached || (state==AppLifecycleState.paused && !busy))lock();}
  Future<void> run(Future<void> Function() fn) async {if(busy)return;touch();setState(()=>busy=true);try{await fn();}catch(e){if(mounted)ScaffoldMessenger.of(context).showSnackBar(const SnackBar(content:Text('Operação não concluída. Confira senha, arquivo e permissões.')));}finally{if(mounted){setState(()=>busy=false);touch();}}}
  Map<String,dynamic> get profile=>Map<String,dynamic>.from(packet!['profile'] as Map);
  Future<void> open() async {if(pass.text.runes.length<12)throw FormatException('Senha');final e=epoch;final pick=await FilePicker.platform.pickFiles();if(pick==null)return; if(!mounted||e!=epoch)return; final path=pick.files.single.path; if(path==null)throw FormatException('Arquivo indisponível'); final f=File(path);if(await f.length()>limit)throw FormatException('Tamanho');if(!mounted||e!=epoch)return;final bytes=await readBoundedPacket(f);if(!mounted||e!=epoch)return;final p=await decodePacket(bytes,pass.text);if(mounted&&e==epoch){setState(()=>packet=p);touch();}}
  Future<void> export() async {final e=epoch;final bytes=await encodePacket(packet!,pass.text);if(!mounted||e!=epoch)return;final dir=await getApplicationDocumentsDirectory();if(!mounted||e!=epoch)return;final f=File('${dir.path}/autoform-${DateTime.now().microsecondsSinceEpoch}.afs');await f.writeAsBytes(bytes,flush:true);if(!mounted||e!=epoch)return;if(Platform.isAndroid){await Share.shareXFiles([XFile(f.path)]);}else if(mounted){ScaffoldMessenger.of(context).showSnackBar(SnackBar(content:Text('Backup criptografado: ${f.path}')));}}
  Future<void> ocr(ImageSource source) async {final e=epoch;final img=await ImagePicker().pickImage(source:source,maxWidth:2400,maxHeight:2400);if(img==null||!mounted||e!=epoch||packet==null)return;final r=TextRecognizer(script:TextRecognitionScript.latin);try{final result=await r.processImage(InputImage.fromFilePath(img.path));if(mounted&&e==epoch&&packet!=null)draft.text=result.text;}finally{await r.close();}}
  void addDraft(){final p=profile;final entries=List<String>.from(p['mobile_drafts']??[]);try{p['mobile_drafts']=appendDraft(entries,draft.text);}on FormatException{ScaffoldMessenger.of(context).showSnackBar(const SnackBar(content:Text('Rascunho inválido ou limite atingido.')));return;}setState(()=>packet!['profile']=p);dirty=true;touch();draft.clear();}
  @override Widget build(BuildContext context)=>Scaffold(appBar:AppBar(title:const Text('AutoForm AI • 1.26'),actions:[if(packet!=null)IconButton(tooltip:'Bloquear cofre',onPressed:lock,icon:const Icon(Icons.lock))]),body:Listener(onPointerDown:(_)=>touch(),child:SafeArea(child:ListView(padding:const EdgeInsets.all(16),children:[
    if(busy)const LinearProgressIndicator(),
    const Text('Versão experimental — use dados fictícios. Transferência offline por arquivo criptografado.'),
    if(packet==null)...[
      TextField(enabled:!busy,controller:pass,obscureText:true,autocorrect:false,enableSuggestions:false,decoration:const InputDecoration(labelText:'Senha de transferência (12+)')),
      FilledButton(onPressed:busy?null:()=>run(open),child:const Text('Abrir pacote do PC')),
      if(Platform.isAndroid) FilledButton(onPressed:busy?null:()=>run(restore),child:const Text('Restaurar cofre local (biometria + senha)')),
    ]else ...[
      const Text('Perfil confirmado (somente leitura)',style:TextStyle(fontSize:20)),
      for(final e in (profile['facts'] as Map).entries) if(e.value is Map && e.value['confirmed']==true) ListTile(title:Text(e.key.toString()),subtitle:Text(e.value['value'].toString())),
      const Divider(),const Text('Assistente profissional local'),
      Wrap(children:[TextButton(onPressed:busy?null:(){draft.text=resumeDraft(profile);touch();},child:const Text('Gerar currículo básico')),TextButton(onPressed:busy?null:(){try{draft.text=jobDraft(draft.text);touch();}catch(_){ScaffoldMessenger.of(context).showSnackBar(const SnackBar(content:Text('Cole a descrição da vaga primeiro.')));}},child:const Text('Organizar vaga colada'))]),
      const Text('Rascunhos para revisão no PC'),
      if(dirty) const Text('Alterações ainda não salvas no cofre local.'),
      if(Platform.isAndroid) Wrap(children:[TextButton(onPressed:busy?null:()=>run(()=>ocr(ImageSource.camera)),child:const Text('Câmera + OCR')),TextButton(onPressed:busy?null:()=>run(()=>ocr(ImageSource.gallery)),child:const Text('Galeria + OCR'))]),
      Form(key:form,child:TextFormField(enabled:!busy,controller:draft,onChanged:(_)=>touch(),maxLines:6,maxLength:20000,decoration:const InputDecoration(labelText:'Texto extraído ou anotação'))),
      FilledButton(onPressed:busy?null:addDraft,child:const Text('Guardar rascunho na sessão')),
      for(final d in (profile['mobile_drafts']??[])) ListTile(title:Text(d.toString(),maxLines:3,overflow:TextOverflow.ellipsis)),
      if(Platform.isAndroid) FilledButton(onPressed:busy?null:()=>run(store),child:const Text('Salvar cofre local protegido')),
      FilledButton(onPressed:busy?null:()=>run(export),child:const Text('Exportar / compartilhar backup criptografado')),
      OutlinedButton(onPressed:busy?null:()=>run(()async{final ok=await LocalAuthentication().authenticate(localizedReason:'Verificar identidade',options:const AuthenticationOptions(biometricOnly:true));if(mounted)ScaffoldMessenger.of(context).showSnackBar(SnackBar(content:Text(ok?'Biometria verificada':'Biometria não confirmada')));}),child:const Text('Testar biometria (não substitui senha)')),
      const Text('O aplicativo não preenche páginas externas nesta versão. Bloquear descarta alterações não salvas ou exportadas.'),
    ]
   ]))));
}

// Bound the actual bytes read, even if file size changes after initial stat.
Future<Uint8List> readBoundedPacket(File file) async {
  final builder=BytesBuilder(copy:false);
  await for(final chunk in file.openRead()) {
    if(builder.length+chunk.length>limit) throw const FormatException('Pacote grande demais');
    builder.add(chunk);
  }
  return builder.takeBytes();
}
