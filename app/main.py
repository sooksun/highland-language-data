"""Private, adult-only LAN pilot. No public release or AI inference endpoints."""
import csv, hashlib, hmac, json, os, re, secrets, sqlite3, subprocess, time, uuid
from contextlib import contextmanager
from pathlib import Path
from fastapi import FastAPI, HTTPException, Request, Response, UploadFile, File, Form
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
ROOT=Path(__file__).resolve().parents[1]
STATIC=Path(__file__).resolve().parent/'static'
LANGS={'ahk':'อาข่า','lhu':'ลาหู่'}
TYPES={'audio','lexicon','parallel_sentence'}
MAX_AUDIO=10*1024*1024
CONSENT_VERSION='pilot-adult-v1'
def data_dir():return Path(os.environ.get('HIGHLAND_PILOT_DIR',ROOT/'pilot-data')).resolve()
@contextmanager
def db():
 d=data_dir();d.mkdir(mode=0o700,parents=True,exist_ok=True)
 c=sqlite3.connect(d/'pilot.sqlite3',timeout=10);c.row_factory=sqlite3.Row
 c.execute('PRAGMA foreign_keys=ON')
 try:
  with c:yield c
 finally:c.close()
def initialize():
 with db() as c:
  c.executescript("""
  CREATE TABLE IF NOT EXISTS users(id TEXT PRIMARY KEY, username TEXT UNIQUE NOT NULL, display_name TEXT NOT NULL, password_hash TEXT NOT NULL, role TEXT NOT NULL CHECK(role IN ('contributor','reviewer','admin')), language TEXT NOT NULL);
  CREATE TABLE IF NOT EXISTS sessions(token TEXT PRIMARY KEY,user_id TEXT REFERENCES users(id),csrf TEXT NOT NULL,expires INTEGER NOT NULL);
  CREATE TABLE IF NOT EXISTS login_attempts(key TEXT NOT NULL, created INTEGER NOT NULL);
  CREATE INDEX IF NOT EXISTS attempts_key ON login_attempts(key,created);
  CREATE TABLE IF NOT EXISTS records(id TEXT PRIMARY KEY,owner TEXT NOT NULL REFERENCES users(id), language TEXT NOT NULL,kind TEXT NOT NULL, dialect TEXT NOT NULL,text TEXT NOT NULL,thai TEXT NOT NULL,domain TEXT NOT NULL,audio_file TEXT,audio_mime TEXT,duration REAL,consent_version TEXT NOT NULL,consented_at INTEGER NOT NULL,training_allowed INTEGER NOT NULL DEFAULT 0, status TEXT NOT NULL,version INTEGER NOT NULL DEFAULT 1,created INTEGER NOT NULL,updated INTEGER NOT NULL);
  CREATE TABLE IF NOT EXISTS reviews(id TEXT PRIMARY KEY,record_id TEXT NOT NULL REFERENCES records(id),reviewer TEXT NOT NULL REFERENCES users(id),version INTEGER NOT NULL,decision TEXT NOT NULL,note TEXT NOT NULL,created INTEGER NOT NULL,UNIQUE(record_id,reviewer,version));
  CREATE TABLE IF NOT EXISTS events(id INTEGER PRIMARY KEY AUTOINCREMENT,record_id TEXT NOT NULL,actor TEXT NOT NULL,action TEXT NOT NULL,version INTEGER NOT NULL,created INTEGER NOT NULL);
  CREATE INDEX IF NOT EXISTS record_scope ON records(language,status);
  """)
def password_hash(password,salt=None):
 salt=salt or secrets.token_hex(16)
 return salt+':'+hashlib.pbkdf2_hmac('sha256',password.encode(),bytes.fromhex(salt),600000).hex()
def add_user(username,display_name,password,role,language):
 if not re.fullmatch(r'[a-zA-Z0-9_.-]{3,40}',username) or not 12<=len(password)<=128 or role not in ('contributor','reviewer','admin') or language not in (*LANGS,'all') or not display_name.strip() or len(display_name)>80:
  raise ValueError('Invalid username, language, role, display name or password (12–128 chars)')
 initialize()
 with db() as c:c.execute('INSERT INTO users VALUES(?,?,?,?,?,?)',(uuid.uuid4().hex,username.lower(),display_name,password_hash(password),role,language))
def uid():return uuid.uuid4().hex
def now():return int(time.time())
def fail(code,msg):raise HTTPException(code,msg)
def scope(user,lang):return user['language']=='all' or user['language']==lang
def secure_cookie():return os.environ.get('HIGHLAND_COOKIE_SECURE','1')!='0'
def get_user(request,mutation=False):
 token=request.cookies.get('hld_session')
 if not token:fail(401,'กรุณาเข้าสู่ระบบ')
 with db() as c:
  row=c.execute('SELECT u.*,s.csrf FROM users u JOIN sessions s ON s.user_id=u.id WHERE s.token=? AND s.expires>?',(hashlib.sha256(token.encode()).hexdigest(),now())).fetchone()
 if row is None:fail(401,'เซสชันหมดอายุ')
 if mutation and not hmac.compare_digest(request.headers.get('X-CSRF-Token',''),row['csrf']):fail(403,'CSRF token ไม่ถูกต้อง')
 return row
def can_review(user):return user['role'] in ('reviewer','admin')
def permitted(row,user):
 return scope(user,row['language']) and (row['owner']==user['id'] or (can_review(user) and row['status']!='withdrawn'))
def public_row(row,user):
 d=dict(row);d['mine']=d.pop('owner')==user['id'];d['has_audio']=bool(d.pop('audio_file'));d.pop('audio_mime');return d
def clean(value,n):return value.strip()[:n]
def audit(c,id,actor,action,version):c.execute('INSERT INTO events(record_id,actor,action,version,created) VALUES(?,?,?,?,?)',(id,actor,action,version,now()))
def require_record(c,id,user):
 r=c.execute('SELECT * FROM records WHERE id=?',(id,)).fetchone()
 if r is None or not permitted(r,user):fail(404,'ไม่พบข้อมูล')
 return r
def validate_fields(kind,lang,text,thai,dialect,domain,user):
 if kind not in TYPES or lang not in LANGS or not scope(user,lang):fail(400,'ภาษา/ชนิดข้อมูลไม่ถูกต้อง')
 if not clean(dialect,120) or not clean(domain,100):fail(400,'กรุณาระบุสำเนียงและหมวด')
 if len(text)>2000 or len(thai)>2000 or len(dialect)>120 or len(domain)>100:fail(400,'ข้อมูลยาวเกินกำหนด')
 if kind!='audio' and (not text.strip() or not thai.strip()):fail(400,'ต้องระบุข้อความและคำแปลภาษาไทย')
def inspect_audio(path):
 try:
  out=subprocess.run(['ffprobe','-v','error','-protocol_whitelist','file,pipe','-format_whitelist','wav,matroska,webm,ogg,mov,mp4,m4a,3gp,3g2,mj2,mp3','-show_entries','format=format_name,duration:stream=codec_type,codec_name,duration','-of','json',str(path)],capture_output=True,text=True,timeout=8,check=True)
  info=json.loads(out.stdout);streams=info.get('streams',[]);fmt=info.get('format',{})
  if not streams or len(streams)!=1 or streams[0].get('codec_type')!='audio':fail(400,'รองรับไฟล์ที่มีเฉพาะเสียง')
  kind=fmt.get('format_name','')
  codec=streams[0].get('codec_name')
  if kind=='wav' and codec in ('pcm_s16le','pcm_s24le','pcm_f32le'):mime='audio/wav'
  elif 'webm' in kind and codec in ('opus','vorbis'):mime='audio/webm'
  elif kind=='ogg' and codec in ('opus','vorbis'):mime='audio/ogg'
  elif ('mp4' in kind or 'mov' in kind) and codec=='aac':mime='audio/mp4'
  elif kind=='mp3' and codec=='mp3':mime='audio/mpeg'
  else:fail(400,'ชนิดไฟล์เสียงไม่รองรับ')
  # Browser MediaRecorder WebM often lacks a duration header. Decode bounded audio to measure actual length.
  out=subprocess.run(['ffmpeg','-nostdin','-v','error','-protocol_whitelist','file,pipe','-format_whitelist','wav,matroska,webm,ogg,mov,mp4,m4a,3gp,3g2,mj2,mp3','-i',str(path),'-t','121','-vn','-ac','1','-ar','8000','-f','s16le','pipe:1'],capture_output=True,timeout=15,check=True)
  duration=len(out.stdout)/16000
  if not 0.2<=duration<=120:fail(400,'เสียงต้องยาว 0.2–120 วินาที')
  return mime,round(duration,3)
 except HTTPException:raise
 except (subprocess.SubprocessError,OSError,ValueError):fail(400,'ตรวจสอบไฟล์เสียงไม่ได้ (ต้องมี ffprobe และ ffmpeg)')
app=FastAPI(title='Highland Language Data Pilot',docs_url=None,redoc_url=None,openapi_url=None)
app.mount('/static',StaticFiles(directory=STATIC),name='static')
@app.middleware('http')
async def security(request:Request,call_next):
 try:
  if int(request.headers.get('content-length','0'))>MAX_AUDIO+128*1024:return JSONResponse({'detail':'ไฟล์ใหญ่เกินขนาด'},413)
 except ValueError:return JSONResponse({'detail':'Invalid length'},400)
 response=await call_next(request)
 response.headers.update({'X-Content-Type-Options':'nosniff','X-Frame-Options':'DENY','Referrer-Policy':'no-referrer','Cache-Control':'no-store','Content-Security-Policy':"default-src 'self'; script-src 'self'; style-src 'self'; media-src 'self' blob:; img-src 'self' data:; connect-src 'self'; object-src 'none'; frame-ancestors 'none'",'Permissions-Policy':'microphone=(self), camera=(), geolocation=()'})
 return response
@app.get('/')
def home():return FileResponse(STATIC/'index.html')
@app.get('/health')
def health():initialize();return {'status':'ok'}
class Login(BaseModel):
 username:str=Field(max_length=40);password:str=Field(max_length=128)
@app.post('/api/login')
def login(body:Login,response:Response,request:Request):
 initialize()
 with db() as c:
  c.execute('BEGIN IMMEDIATE')
  key=hashlib.sha256((body.username.lower()+'|'+(request.client.host if request.client else 'unknown')).encode()).hexdigest()
  c.execute('DELETE FROM login_attempts WHERE created<?',(now()-300,))
  if c.execute('SELECT COUNT(*) FROM login_attempts WHERE key=?',(key,)).fetchone()[0]>=5:fail(429,'ลองใหม่อีกครั้งใน 5 นาที')
  c.execute('INSERT INTO login_attempts VALUES(?,?)',(key,now()))
  c.commit()
  u=c.execute('SELECT * FROM users WHERE username=?',(body.username.lower(),)).fetchone()
  # use comparable password hashing work even for missing user
  expected=u['password_hash'] if u else password_hash('not-a-valid-password','00000000000000000000000000000000')
  valid=hmac.compare_digest(password_hash(body.password,expected.split(':')[0]),expected)
  if not u or not valid:fail(401,'ชื่อผู้ใช้หรือรหัสผ่านไม่ถูกต้อง')
  c.execute('DELETE FROM login_attempts WHERE key=?',(key,))
  token=secrets.token_urlsafe(32);csrf=secrets.token_urlsafe(24)
  c.execute('DELETE FROM sessions WHERE expires<=?',(now(),))
  c.execute('INSERT INTO sessions VALUES(?,?,?,?)',(hashlib.sha256(token.encode()).hexdigest(),u['id'],csrf,now()+8*3600))
 response.set_cookie('hld_session',token,httponly=True,samesite='strict',secure=secure_cookie(),max_age=8*3600,path='/')
 return {'ok':True}
@app.get('/api/session')
def session(request:Request):
 u=get_user(request)
 return {'display_name':u['display_name'],'role':u['role'],'language':u['language'],'csrf':u['csrf'],'languages':{k:v for k,v in LANGS.items() if scope(u,k)}}
@app.post('/api/logout')
def logout(request:Request,response:Response):
 get_user(request,True)
 with db() as c:c.execute('DELETE FROM sessions WHERE token=?',(hashlib.sha256(request.cookies['hld_session'].encode()).hexdigest(),))
 response.delete_cookie('hld_session',path='/');return {'ok':True}
@app.get('/api/reference')
def reference(request:Request,language:str='',q:str=''):
 u=get_user(request)
 if language and (language not in LANGS or not scope(u,language)):fail(403,'ไม่มีสิทธิ')
 with (ROOT/'data/reference/asjp/wordlists.csv').open(encoding='utf-8') as f:
  rows=[r for r in csv.DictReader(f) if r['language_id'] in LANGS and scope(u,r['language_id']) and (not language or r['language_id']==language) and (not q or q.casefold() in (r['english_gloss']+' '+r['asjp_form']).casefold())]
 return {'rows':rows[:200],'notice':'ASJP reference only; not locally approved spelling or Thai translation'}
@app.get('/api/records')
def records(request:Request):
 u=get_user(request)
 with db() as c:rows=c.execute('SELECT * FROM records ORDER BY updated DESC LIMIT 2000').fetchall()
 return {'rows':[public_row(r,u) for r in rows if permitted(r,u)]}
@app.post('/api/records',status_code=201)
async def create(request:Request,kind:str=Form(...),language:str=Form(...),dialect:str=Form(...),text:str=Form(''),thai:str=Form(''),domain:str=Form(...),adult_self:str=Form(''),internal_consent:str=Form(''),training_allowed:str=Form(''),audio:UploadFile|None=File(None)):
 u=get_user(request,True);validate_fields(kind,language,text,thai,dialect,domain,u)
 if adult_self!='yes' or internal_consent!='yes':fail(400,'นำร่องผู้ใหญ่ที่ให้ข้อมูลของตนเองและยินยอมเท่านั้น')
 if bool(audio)!=(kind=='audio'):fail(400,'ชนิดข้อมูลและไฟล์ไม่ตรงกัน')
 id=uid();filename=None;mime=None;duration=None;p=None
 try:
  if audio:
   d=data_dir()/'audio';d.mkdir(mode=0o700,parents=True,exist_ok=True)
   filename=id+'.media';p=d/filename
   b=await audio.read(MAX_AUDIO+1)
   if len(b)>MAX_AUDIO or not b:fail(413,'ขนาดไฟล์เสียงต้องไม่เกิน 10 MB')
   with p.open('xb') as f:f.write(b)
   p.chmod(0o600);mime,duration=inspect_audio(p)
  with db() as c:
   c.execute('INSERT INTO records(id,owner,language,kind,dialect,text,thai,domain,audio_file,audio_mime,duration,consent_version,consented_at,training_allowed,status,created,updated) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',(id,u['id'],language,kind,dialect.strip(),text.strip(),thai.strip(),domain.strip(),filename,mime,duration,CONSENT_VERSION,now(),int(training_allowed=='yes'),'submitted',now(),now()))
   audit(c,id,u['id'],'submit',1)
 except Exception:
  if p and p.exists():p.unlink()
  raise
 finally:
  if audio:await audio.close()
 return {'id':id,'status':'submitted'}
@app.get('/api/records/{id}/audio')
def audio_get(id:str,request:Request):
 u=get_user(request)
 with db() as c:r=require_record(c,id,u)
 if r['status']=='withdrawn' or not r['audio_file']:fail(404,'ไม่มีไฟล์เสียง')
 return FileResponse(data_dir()/'audio'/r['audio_file'],media_type=r['audio_mime'])
class Edit(BaseModel):
 text:str=Field(max_length=2000);thai:str=Field(max_length=2000);dialect:str=Field(max_length=120);domain:str=Field(max_length=100);version:int
@app.patch('/api/records/{id}')
def edit(id:str,body:Edit,request:Request):
 u=get_user(request,True)
 with db() as c:
  c.execute('BEGIN IMMEDIATE');r=require_record(c,id,u)
  if r['owner']!=u['id'] or r['status'] not in ('submitted','needs_revision'):fail(403,'แก้ไขได้เฉพาะข้อมูลของตนที่ยังไม่อนุมัติ')
  if r['version']!=body.version:fail(409,'ข้อมูลถูกแก้ไขแล้ว กรุณาโหลดใหม่')
  validate_fields(r['kind'],r['language'],body.text,body.thai,body.dialect,body.domain,u)
  c.execute("UPDATE records SET text=?,thai=?,dialect=?,domain=?,version=version+1,status='submitted',updated=? WHERE id=?",(body.text.strip(),body.thai.strip(),body.dialect.strip(),body.domain.strip(),now(),id))
  audit(c,id,u['id'],'revise',r['version']+1)
 return {'status':'submitted'}
class Review(BaseModel):
 decision:str;note:str=Field(default='',max_length=1000);version:int
@app.get('/api/records/{id}/reviews')
def reviews(id:str,request:Request):
 u=get_user(request)
 with db() as c:
  r=require_record(c,id,u)
  return {'rows':[dict(x) for x in c.execute('SELECT decision,note,version,created FROM reviews WHERE record_id=? ORDER BY created',(id,)).fetchall()]}
@app.post('/api/records/{id}/reviews')
def review(id:str,body:Review,request:Request):
 u=get_user(request,True)
 if not can_review(u):fail(403,'ต้องเป็นผู้ตรวจสอบ')
 if body.decision not in ('approve','revise') or (body.decision=='revise' and not body.note.strip()):fail(400,'กรุณาระบุผลและเหตุผล')
 with db() as c:
  c.execute('BEGIN IMMEDIATE');r=require_record(c,id,u)
  if r['owner']==u['id']:fail(403,'ห้ามตรวจข้อมูลของตนเอง')
  if r['version']!=body.version or r['status']!='submitted':fail(409,'รายการไม่อยู่ในรุ่นที่รอตรวจ')
  if body.decision=='approve' and (not r['text'].strip() or not r['thai'].strip()):fail(400,'ต้องมีข้อความและคำแปลก่อนอนุมัติ')
  try:c.execute('INSERT INTO reviews VALUES(?,?,?,?,?,?,?)',(uid(),id,u['id'],r['version'],body.decision,body.note.strip(),now()))
  except sqlite3.IntegrityError:fail(409,'ตรวจรายการรุ่นนี้แล้ว')
  n=c.execute("SELECT COUNT(*) FROM reviews WHERE record_id=? AND version=? AND decision='approve'",(id,r['version'])).fetchone()[0]
  status='needs_revision' if body.decision=='revise' else ('approved' if n>=2 else 'submitted')
  c.execute('UPDATE records SET status=?,updated=? WHERE id=?',(status,now(),id));audit(c,id,u['id'],'review:'+body.decision,r['version'])
 return {'status':status,'approvals':n}
@app.post('/api/records/{id}/withdraw')
def withdraw(id:str,request:Request):
 u=get_user(request,True)
 with db() as c:
  c.execute('BEGIN IMMEDIATE');r=require_record(c,id,u)
  if r['owner']!=u['id']:fail(403,'เฉพาะเจ้าของข้อมูล')
  c.execute("UPDATE records SET status='withdrawn',training_allowed=0,updated=? WHERE id=?",(now(),id));audit(c,id,u['id'],'withdraw',r['version'])
 return {'status':'withdrawn'}
