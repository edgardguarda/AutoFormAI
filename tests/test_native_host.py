import io,json,struct,unittest
from autoform.native_host import dispatch,serve,MAX
class Native(unittest.TestCase):
    def msg(self):return {'op':'inspect','origin':'http://localhost:8000','fields':[{'type':'text','required':True}]}
    def test_inspect(self):self.assertEqual(dispatch(self.msg())['required'],1)
    def test_external(self):
        m=self.msg();m['origin']='https://linkedin.com'
        with self.assertRaises(ValueError):dispatch(m)
    def test_no_values(self):
        m=self.msg();m['fields'][0]['value']='secret'
        with self.assertRaises(ValueError):dispatch(m)
    def test_no_vault(self):
        with self.assertRaises(ValueError):dispatch({'op':'vault'})
    def test_frame(self):
        b=json.dumps({'op':'ping'}).encode();out=io.BytesIO();serve(io.BytesIO(struct.pack('=I',len(b))+b),out);self.assertTrue(json.loads(out.getvalue()[4:])['ok'])
    def test_large(self):
        out=io.BytesIO();serve(io.BytesIO(struct.pack('=I',MAX+1)),out);self.assertEqual(out.getvalue(),b'')
    def test_duplicate(self):
        b=b'{"op":"ping","op":"vault"}';out=io.BytesIO();serve(io.BytesIO(struct.pack('=I',len(b))+b),out);self.assertFalse(json.loads(out.getvalue()[4:])['ok'])

class VaultAttachment(unittest.TestCase):
    def test_integrity(self):
        import base64,hashlib
        from autoform.profile import Profile
        from autoform.complex_forms import vault_attachment
        p=Profile();raw=b'test';p.data['documents']=[dict(id='a',name='a.pdf',size=4,kind='Currículo',original=base64.b64encode(raw).decode(),sha256=hashlib.sha256(raw).hexdigest())]
        self.assertEqual(vault_attachment(p,'a','.pdf'),('a.pdf',raw))
        with self.assertRaises(ValueError):vault_attachment(p,'a','.png')
        p.data['documents'][0]['sha256']='wrong'
        with self.assertRaises(ValueError):vault_attachment(p,'a','.pdf')
