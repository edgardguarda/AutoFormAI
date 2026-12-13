package br.autoform.autoform_mobile

import android.os.Bundle
import android.security.keystore.KeyGenParameterSpec
import android.security.keystore.KeyProperties
import android.view.WindowManager
import androidx.biometric.BiometricPrompt
import androidx.core.content.ContextCompat
import io.flutter.embedding.android.FlutterFragmentActivity
import io.flutter.embedding.engine.FlutterEngine
import io.flutter.plugin.common.MethodChannel
import java.security.KeyStore
import javax.crypto.Cipher
import javax.crypto.KeyGenerator
import javax.crypto.SecretKey
import javax.crypto.spec.GCMParameterSpec
import android.util.AtomicFile
import java.io.File

class MainActivity : FlutterFragmentActivity() {
    private val alias = "autoform.mobile.v1"
    private val file by lazy { AtomicFile(File(noBackupFilesDir,"profile.afk")) }
    private fun hasStoredData() = file.baseFile.exists() || File(file.baseFile.path + ".bak").exists() || File(file.baseFile.path + ".new").exists()
    private var pending = false
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        window.addFlags(WindowManager.LayoutParams.FLAG_SECURE)
    }
    private fun key(create: Boolean): SecretKey {
        val ks=KeyStore.getInstance("AndroidKeyStore").apply { load(null) }
        (ks.getKey(alias,null) as? SecretKey)?.let { return it }
        require(create) { "Chave indisponível; restaure backup AFS" }
        val gen=KeyGenerator.getInstance(KeyProperties.KEY_ALGORITHM_AES,"AndroidKeyStore")
        gen.init(KeyGenParameterSpec.Builder(alias,KeyProperties.PURPOSE_ENCRYPT or KeyProperties.PURPOSE_DECRYPT)
            .setBlockModes(KeyProperties.BLOCK_MODE_GCM).setEncryptionPaddings(KeyProperties.ENCRYPTION_PADDING_NONE)
            .setKeySize(256).setUserAuthenticationRequired(true).setUserAuthenticationValidityDurationSeconds(-1)
            .setInvalidatedByBiometricEnrollment(true).build())
        return gen.generateKey()
    }
    override fun configureFlutterEngine(engine: FlutterEngine) {
        super.configureFlutterEngine(engine)
        MethodChannel(engine.dartExecutor.binaryMessenger,"br.autoform/security").setMethodCallHandler { call,result ->
            if(call.method !in listOf("save","load")){result.notImplemented();return@setMethodCallHandler}
            if(pending){result.error("busy","Operação em andamento",null);return@setMethodCallHandler}
            try {
                val saving=call.method=="save"
                val bytes=if(saving) call.arguments as ByteArray else {
                    if(!hasStoredData()){result.success(null);return@setMethodCallHandler}
                    file.openRead().use { input ->
                        require(input.channel.size() <= 64L*1024*1024+28); input.readBytes()
                    }
                }
                require(bytes.size in (if(saving) 48 else 76)..(64*1024*1024+(if(saving) 0 else 28)))
                val cipher=Cipher.getInstance("AES/GCM/NoPadding")
                if(saving)cipher.init(Cipher.ENCRYPT_MODE,key(!hasStoredData())) else cipher.init(Cipher.DECRYPT_MODE,key(false),GCMParameterSpec(128,bytes.copyOfRange(0,12)))
                pending=true
                val prompt=BiometricPrompt(this,ContextCompat.getMainExecutor(this),object:BiometricPrompt.AuthenticationCallback(){
                    override fun onAuthenticationError(code:Int,message:CharSequence){pending=false;result.error("auth","Autenticação cancelada",null)}
                    override fun onAuthenticationSucceeded(auth:BiometricPrompt.AuthenticationResult){
                        try {
                            val c=auth.cryptoObject?.cipher ?: error("Cipher ausente")
                            if(saving){val encrypted=c.doFinal(bytes);val stream=file.startWrite();try{stream.write(c.iv+encrypted);file.finishWrite(stream)}catch(e:Exception){file.failWrite(stream);throw e};result.success(null)}
                            else result.success(c.doFinal(bytes.copyOfRange(12,bytes.size)))
                        }catch(e:Exception){result.error("storage","Falha de armazenamento",null)}finally{pending=false}
                    }
                })
                prompt.authenticate(BiometricPrompt.PromptInfo.Builder().setTitle("AutoForm AI").setSubtitle("Autorizar acesso ao cofre local").setNegativeButtonText("Cancelar").setAllowedAuthenticators(androidx.biometric.BiometricManager.Authenticators.BIOMETRIC_STRONG).build(),BiometricPrompt.CryptoObject(cipher))
            }catch(e:Exception){pending=false;result.error("storage","Cofre indisponível",null)}
        }
    }
}
