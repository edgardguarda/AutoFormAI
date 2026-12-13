'use strict';
document.getElementById('scan').addEventListener('click',async()=>{
 const out=document.getElementById('out');
 try {
 const [tab]=await chrome.tabs.query({active:true,currentWindow:true});
 const u=new URL(tab.url);
 if(!['http:','https:'].includes(u.protocol)||!['localhost','127.0.0.1','[::1]'].includes(u.hostname))throw Error('Somente página local de teste.');
 const [{result}]=await chrome.scripting.executeScript({target:{tabId:tab.id},func:()=>{
 if(!['localhost','127.0.0.1','[::1]'].includes(location.hostname))throw Error('Origem alterada');
 return Array.from(document.querySelectorAll('input,select,textarea')).slice(0,300).map(e=>({type:e.type,required:e.required}));
 }});
 const fields=result.filter(f=>['text','email','tel','number','date','select-one','select-multiple','textarea','checkbox','radio','file'].includes(f.type));
 const reply=await chrome.runtime.sendNativeMessage('com.autoformai.bridge',{op:'inspect',origin:u.origin,fields});
 out.textContent=JSON.stringify(reply,null,2);
 }catch(e){out.textContent=String(e.message||e);}
});
