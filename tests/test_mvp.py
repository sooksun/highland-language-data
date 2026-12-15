import io, os, tempfile, unittest, wave
from fastapi.testclient import TestClient
from app.main import app, add_user
class PilotTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.tmp=tempfile.TemporaryDirectory()
  cls.old={k:os.environ.get(k) for k in ['HIGHLAND_PILOT_DIR','HIGHLAND_COOKIE_SECURE']}
  os.environ['HIGHLAND_PILOT_DIR']=cls.tmp.name;os.environ['HIGHLAND_COOKIE_SECURE']='0'
  for name,role,lang in [('speaker','contributor','ahk'),('reviewer1','reviewer','ahk'),('reviewer2','reviewer','ahk'),('other','reviewer','lhu')]:
   add_user(name,name,'local-test-only-strong',role,lang)
 @classmethod
 def tearDownClass(cls):
  cls.tmp.cleanup()
  for k,v in cls.old.items():
   if v is None:os.environ.pop(k,None)
   else:os.environ[k]=v
 def client(self,user):
  c=TestClient(app);self.assertEqual(c.post('/api/login',json={'username':user,'password':'local-test-only-strong'}).status_code,200)
  c.headers['X-CSRF-Token']=c.get('/api/session').json()['csrf'];return c
 def fields(self,kind='lexicon'):
  return {'kind':kind,'language':'ahk','dialect':'test-only invented label','domain':'test','text':'synthetic text','thai':'synthetic translation','adult_self':'yes','internal_consent':'yes'}
 def make_record(self,c):
  r=c.post('/api/records',data=self.fields());self.assertEqual(r.status_code,201,r.text);return r.json()['id']
 def test_login_throttle_and_static(self):
  with TestClient(app) as c:
   self.assertEqual(c.get("/").status_code,200)
   self.assertEqual(c.get("/static/app.js").status_code,200)
   self.assertEqual(c.get("/").headers["x-frame-options"],"DENY")
   for _ in range(5):self.assertEqual(c.post("/api/login",json={"username":"nonexistent","password":"wrong"}).status_code,401)
   self.assertEqual(c.post("/api/login",json={"username":"nonexistent","password":"wrong"}).status_code,429)
 def test_consent_and_scope(self):
  with self.client('speaker') as c:
   f=self.fields();f['adult_self']='';self.assertEqual(c.post('/api/records',data=f).status_code,400)
   f=self.fields();f['language']='lhu';self.assertEqual(c.post('/api/records',data=f).status_code,400)
   c.headers.pop('X-CSRF-Token');self.assertEqual(c.post('/api/records',data=self.fields()).status_code,403)
  with TestClient(app) as c:self.assertEqual(c.get('/api/records').status_code,401)
 def test_two_reviews_and_withdrawal(self):
  with self.client('speaker') as c,self.client('reviewer1') as r1,self.client('reviewer2') as r2,self.client('other') as other:
   id=self.make_record(c);path=f'/api/records/{id}'
   self.assertEqual(other.get(path+'/reviews').status_code,404)
   payload={'decision':'approve','version':1}
   self.assertEqual(c.post(path+'/reviews',json=payload).status_code,403)
   self.assertEqual(r1.post(path+'/reviews',json=payload).json()['status'],'submitted')
   self.assertEqual(r1.post(path+'/reviews',json=payload).status_code,409)
   self.assertEqual(r2.post(path+'/reviews',json=payload).json()['status'],'approved')
   self.assertEqual(c.post(path+'/withdraw',json={}).json()['status'],'withdrawn')
   self.assertEqual(r1.get(path+'/reviews').status_code,404)
 def test_versioning(self):
  with self.client('speaker') as c,self.client('reviewer1') as r1,self.client('reviewer2') as r2:
   id=self.make_record(c);path=f'/api/records/{id}'
   self.assertEqual(r1.post(path+'/reviews',json={'decision':'approve','version':1}).status_code,200)
   self.assertEqual(r2.post(path+'/reviews',json={'decision':'revise','note':'synthetic correction','version':1}).json()['status'],'needs_revision')
   edit={'text':'synthetic revised','thai':'synthetic translated','dialect':'test','domain':'test','version':1}
   self.assertEqual(c.patch(path,json=edit).status_code,200)
   self.assertEqual(r1.post(path+'/reviews',json={'decision':'approve','version':1}).status_code,409)
   self.assertEqual(r1.post(path+'/reviews',json={'decision':'approve','version':2}).json()['approvals'],1)
 def test_audio_private_and_format(self):
  with self.client('speaker') as c,self.client('reviewer1') as r,self.client('other') as other:
   fake=c.post('/api/records',data=self.fields('audio'),files={'audio':('bad.wav',b'not audio','audio/wav')});self.assertEqual(fake.status_code,400)
   b=io.BytesIO()
   with wave.open(b,'wb') as f:f.setnchannels(1);f.setsampwidth(2);f.setframerate(8000);f.writeframes(b'\x00\x00'*8000)
   payload=self.fields('audio');payload['text']='';payload['thai']=''
   res=c.post('/api/records',data=payload,files={'audio':('sample.wav',b.getvalue(),'audio/wav')});self.assertEqual(res.status_code,201,res.text)
   id=res.json()['id'];path=f'/api/records/{id}'
   self.assertEqual(other.get(path+'/audio').status_code,404)
   self.assertEqual(r.get(path+'/audio').content,b.getvalue())
   self.assertEqual(r.post(path+'/reviews',json={'decision':'approve','version':1}).status_code,400)
   c.post(path+'/withdraw',json={});self.assertEqual(c.get(path+'/audio').status_code,404);self.assertEqual(r.get(path+'/audio').status_code,404)
if __name__=='__main__':unittest.main()
