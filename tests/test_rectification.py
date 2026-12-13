import io, unittest
from unittest.mock import patch
from PIL import Image, ImageDraw
from autoform.perspective import rectify
from autoform.documents import extract
from autoform.profile import Profile
from autoform.jobs import Jobs
from autoform.connectors import fetch
from autoform.semantic import Field, identify, learn

class RectificationTest(unittest.TestCase):
    def test_geometry(self):
        img=Image.new('RGB',(200,200),'white'); ImageDraw.Draw(img).polygon([(20,20),(180,30),(160,170),(30,180)],fill='black')
        out=rectify(img,[(20,20),(180,30),(160,170),(30,180)])
        self.assertEqual(out.size,(160,160)); self.assertEqual(out.getpixel((80,80)),(0,0,0))
    def test_invalid(self):
        img=Image.new('RGB',(200,200))
        for corners in ([(0,0),(199,199),(199,0),(0,199)],[(0,0),(200,0),(199,199),(0,199)],[(0,0),(float('nan'),0),(199,199),(0,199)],[(0,0)]*4):
            with self.subTest(corners=corners),self.assertRaises(ValueError):rectify(img,corners)
    def test_budget(self):
        with self.assertRaises(ValueError):rectify(Image.new('RGB',(100,100)),[(0,0),(99,0),(99,99),(0,99)],max_pixels=9999)
    def test_pipeline(self):
        buf=io.BytesIO(); Image.new('RGB',(100,100),'white').save(buf,format='PNG')
        with patch('autoform.documents.ocr',return_value='teste') as ocr:
            self.assertEqual(extract(buf.getvalue(),'.png',corners=[(0,0),(99,0),(99,99),(0,99)]),('teste','OCR perspectiva manual'))
            self.assertEqual(ocr.call_args.args[0].size,(99,99))
    def test_consent(self):
        with self.assertRaises(ValueError):Jobs(Profile()).add(role='a',company='b',url='https://example.org',description='c',source='d',authorized='false')
        with self.assertRaises(ValueError):fetch('greenhouse','example',authorized='false')
    def test_credentials(self):
        p=Profile()
        for label in ('API key','Código de autenticação','One time password','IBAN','Validade do cartão'):
            f=Field(label,site='https://example.org'); self.assertEqual(identify(p,f)[0],[])
            with self.assertRaises(ValueError):learn(p,f,'email')
