import unittest,io,json,urllib.parse
from autoform.google_oauth import authorization_url,callback_code,exchange,authorize,challenge
from autoform.google_read import request,SCOPES
class OAuthTests(unittest.TestCase):
    def test_pkce(self):
        self.assertEqual(challenge('dBjftJeZ4CVP-mB92K27uhbUJU1p1r_wW1gFWFOEjXk'),'E9Melhoa2OwvFrEMTJguCHaoeK1t8URWbuGJSstw-cM')
    def test_url(self):
        q=urllib.parse.parse_qs(urllib.parse.urlsplit(authorization_url('client','drive','http://127.0.0.1:123/oauth/callback','state','verifier')).query)
        self.assertEqual(q['scope'],[SCOPES['drive']]);self.assertEqual(q['code_challenge_method'],['S256']);self.assertNotIn('client_secret',q)
    def test_callback(self):
        self.assertEqual(callback_code('/oauth/callback?state=s&code=c','s'),'c')
        for path in ['/oauth/callback?state=x&code=c','/oauth/callback?state=s&state=s&code=c','/other?state=s&code=c','/oauth/callback?state=s&error=denied']:
            with self.assertRaises(ValueError):callback_code(path,'s')
    def test_exchange(self):
        def fake(req,timeout):
            self.assertEqual(req.full_url,'https://oauth2.googleapis.com/token');self.assertIn(b'code_verifier=v',req.data)
            return io.BytesIO(json.dumps(dict(token_type='Bearer',access_token='abc',scope=SCOPES['drive'])).encode())
        self.assertEqual(exchange('id','secret','c','http://127.0.0.1:123/oauth/callback','v','drive',fake),'abc')
    def test_scope(self):
        with self.assertRaises(ValueError):exchange('id','secret','c','r','v','drive',lambda *a,**k:io.BytesIO(b'{"token_type":"Bearer","access_token":"abc","scope":"other"}'))
    def test_consent(self):
        with self.assertRaises(ValueError):authorize('id','secret','drive')
    def test_duplicate_response(self):
        with self.assertRaises(ValueError):request('drive','abc',consent=True,transport=lambda *a,**k:io.BytesIO(b'{"files":[],"files":[]}'))
