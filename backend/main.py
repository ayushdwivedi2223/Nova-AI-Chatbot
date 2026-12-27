import os, sqlite3, uuid, json, secrets, hashlib, hmac
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal

from fastapi import FastAPI, HTTPException, UploadFile, File, Depends, Header
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from dotenv import load_dotenv
from groq import Groq

load_dotenv()
ROOT=Path(__file__).resolve().parent.parent
DATA_DIR=Path(os.getenv('DATA_DIR',str(ROOT/'data'))); DATA_DIR.mkdir(parents=True,exist_ok=True)
UPLOAD_DIR=Path(os.getenv('UPLOAD_DIR',str(ROOT/'uploads'))); UPLOAD_DIR.mkdir(parents=True,exist_ok=True)
DB_PATH=Path(os.getenv('DB_PATH',str(DATA_DIR/'nova.sqlite3')))
MAX_UPLOAD_MB=int(os.getenv('MAX_UPLOAD_MB','20'))
app=FastAPI(title='Nova AI API',version='3.0.0')
app.add_middleware(CORSMiddleware,allow_origins=['*'],allow_credentials=False,allow_methods=['*'],allow_headers=['*'])

class ChatMessage(BaseModel):
    role: Literal['user','assistant','system']; content: str=Field(min_length=1,max_length=30000)
class ChatRequest(BaseModel):
    messages: list[ChatMessage]=Field(min_length=1,max_length=40); model: str='openai/gpt-oss-20b'
class ConversationCreate(BaseModel): title: str=Field(default='New conversation',max_length=120)
class MessagesSave(BaseModel): messages: list[dict]
class AuthPayload(BaseModel): email: str=Field(min_length=5,max_length=254); password: str=Field(min_length=8,max_length=128)
class ProfileUpdate(BaseModel):
    name: str=Field(min_length=1,max_length=80)
    username: str=Field(min_length=3,max_length=30)
    email: str=Field(min_length=5,max_length=254)
    builder_profile_name: str=Field(min_length=1,max_length=80)
class DeleteAccountPayload(BaseModel): password: str=Field(min_length=8,max_length=128)
ALLOWED_MODELS={'openai/gpt-oss-20b','openai/gpt-oss-120b','qwen/qwen3.8-27b'}

def now(): return datetime.now(timezone.utc).isoformat(timespec='seconds')
def connect():
    con=sqlite3.connect(DB_PATH); con.row_factory=sqlite3.Row; return con
def init_db():
    with connect() as con:
        con.execute('CREATE TABLE IF NOT EXISTS users (id TEXT PRIMARY KEY,email TEXT UNIQUE NOT NULL,password_hash TEXT NOT NULL,created_at TEXT NOT NULL)')
        user_cols=[r['name'] for r in con.execute('PRAGMA table_info(users)').fetchall()]
        for column in ('name','username','builder_profile_name'):
            if column not in user_cols:
                con.execute(f"ALTER TABLE users ADD COLUMN {column} TEXT NOT NULL DEFAULT ''")
        # Backfill profiles for accounts created by older Nova AI versions.
        rows=con.execute("SELECT id,email FROM users WHERE username='' OR name='' OR builder_profile_name=''").fetchall()
        for row in rows:
            base=''.join(ch.lower() for ch in row['email'].split('@')[0] if ch.isalnum() or ch in '._-')[:22] or 'novauser'
            candidate=f'{base}_{row["id"][:5]}'
            con.execute("UPDATE users SET name=CASE WHEN name='' THEN ? ELSE name END, username=CASE WHEN username='' THEN ? ELSE username END, builder_profile_name=CASE WHEN builder_profile_name='' THEN ? ELSE builder_profile_name END WHERE id=?",(row['email'].split('@')[0].replace('.',' ').replace('_',' ').title(),candidate,row['email'].split('@')[0].replace('.',' ').replace('_',' ').title(),row['id']))
        con.execute('CREATE UNIQUE INDEX IF NOT EXISTS idx_users_username ON users(username)')
        con.execute('CREATE TABLE IF NOT EXISTS sessions (token TEXT PRIMARY KEY,user_id TEXT NOT NULL,created_at TEXT NOT NULL,FOREIGN KEY(user_id) REFERENCES users(id))')
        con.execute("CREATE TABLE IF NOT EXISTS conversations (id TEXT PRIMARY KEY,title TEXT NOT NULL,messages TEXT NOT NULL DEFAULT '[]',created_at TEXT NOT NULL,updated_at TEXT NOT NULL,owner_id TEXT NOT NULL DEFAULT 'legacy')")
        cols=[r['name'] for r in con.execute('PRAGMA table_info(conversations)').fetchall()]
        if 'owner_id' not in cols: con.execute("ALTER TABLE conversations ADD COLUMN owner_id TEXT NOT NULL DEFAULT 'legacy'")
init_db()

def hash_password(password: str, salt: bytes|None=None):
    salt=salt or secrets.token_bytes(16)
    digest=hashlib.pbkdf2_hmac('sha256',password.encode(),salt,310000)
    return salt.hex()+':'+digest.hex()
def verify_password(password, stored):
    try:
        salt_hex,digest_hex=stored.split(':',1)
        actual=hashlib.pbkdf2_hmac('sha256',password.encode(),bytes.fromhex(salt_hex),310000).hex()
        return hmac.compare_digest(actual,digest_hex)
    except Exception: return False

def current_user(authorization: str|None=Header(default=None)):
    if not authorization or not authorization.startswith('Bearer '): raise HTTPException(401,'Please sign in to access your account.')
    token=authorization[7:].strip()
    with connect() as con:
        row=con.execute('SELECT users.id,users.email,users.name,users.username,users.builder_profile_name,users.password_hash FROM sessions JOIN users ON users.id=sessions.user_id WHERE sessions.token=?',(token,)).fetchone()
    if not row: raise HTTPException(401,'Your session has expired. Please sign in again.')
    return dict(row)

def public_user(user):
    return {'id':user['id'],'name':user.get('name',''),'username':user.get('username',''),'email':user['email'],'builder_profile_name':user.get('builder_profile_name','')}

@app.get('/')
def root(): return {'message':'Nova AI API is running','version':'3.0.0','docs':'/docs'}
@app.get('/health')
def health(): return {'status':'ok'}
@app.post('/auth/register')
def register(payload:AuthPayload):
    email=payload.email.lower().strip()
    if '@' not in email or '.' not in email.rsplit('@',1)[-1]: raise HTTPException(400,'Enter a valid email address.')
    if len(payload.password)<8: raise HTTPException(400,'Password must contain at least 8 characters.')
    uid=str(uuid.uuid4()); token=secrets.token_urlsafe(40); stamp=now()
    base=''.join(ch.lower() for ch in email.split('@')[0] if ch.isalnum() or ch in '._-')[:22] or 'novauser'
    username=f'{base}_{uid[:5]}'
    display_name=email.split('@')[0].replace('.',' ').replace('_',' ').title()
    try:
        with connect() as con:
            con.execute('INSERT INTO users(id,email,password_hash,created_at,name,username,builder_profile_name) VALUES(?,?,?,?,?,?,?)',(uid,email,hash_password(payload.password),stamp,display_name,username,display_name))
            con.execute('INSERT INTO sessions(token,user_id,created_at) VALUES(?,?,?)',(token,uid,stamp))
            user=con.execute('SELECT * FROM users WHERE id=?',(uid,)).fetchone()
    except sqlite3.IntegrityError: raise HTTPException(409,'An account with this email already exists. Please sign in.')
    return {'token':token,'user':public_user(dict(user))}
@app.post('/auth/login')
def login(payload:AuthPayload):
    email=payload.email.lower().strip()
    if '@' not in email or '.' not in email.rsplit('@',1)[-1]: raise HTTPException(400,'Enter a valid email address.')
    with connect() as con: user=con.execute('SELECT * FROM users WHERE email=?',(email,)).fetchone()
    if not user or not verify_password(payload.password,user['password_hash']): raise HTTPException(401,'Incorrect email or password.')
    token=secrets.token_urlsafe(40)
    with connect() as con: con.execute('INSERT INTO sessions(token,user_id,created_at) VALUES(?,?,?)',(token,user['id'],now()))
    return {'token':token,'user':public_user(dict(user))}
@app.post('/auth/logout')
def logout(user=Depends(current_user),authorization: str|None=Header(default=None)):
    token=authorization[7:].strip()
    with connect() as con: con.execute('DELETE FROM sessions WHERE token=?',(token,))
    return {'logged_out':True}

@app.get('/auth/me')
def get_me(user=Depends(current_user)):
    return public_user(user)

@app.put('/auth/profile')
def update_profile(payload:ProfileUpdate,user=Depends(current_user)):
    name=payload.name.strip()
    username=payload.username.strip().lower()
    email=payload.email.strip().lower()
    builder_name=payload.builder_profile_name.strip()
    if not name or not builder_name: raise HTTPException(400,'Name fields cannot be empty.')
    if len(username)<3 or len(username)>30 or not all(ch.isalnum() or ch in '._-' for ch in username):
        raise HTTPException(400,'Username must be 3–30 characters and use only letters, numbers, dots, underscores or hyphens.')
    if '@' not in email or '.' not in email.rsplit('@',1)[-1]: raise HTTPException(400,'Enter a valid email address.')
    with connect() as con:
        existing=con.execute('SELECT id FROM users WHERE (email=? OR username=?) AND id<>?',(email,username,user['id'])).fetchone()
        if existing: raise HTTPException(409,'That email address or username is already in use.')
        con.execute('UPDATE users SET name=?,username=?,email=?,builder_profile_name=? WHERE id=?',(name,username,email,builder_name,user['id']))
        updated=con.execute('SELECT id,email,name,username,builder_profile_name FROM users WHERE id=?',(user['id'],)).fetchone()
    return dict(updated)

@app.delete('/auth/account')
def delete_account(payload:DeleteAccountPayload,user=Depends(current_user)):
    if not verify_password(payload.password,user['password_hash']):
        raise HTTPException(401,'The password you entered is incorrect.')
    with connect() as con:
        con.execute('DELETE FROM conversations WHERE owner_id=?',(user['id'],))
        con.execute('DELETE FROM sessions WHERE user_id=?',(user['id'],))
        con.execute('DELETE FROM users WHERE id=?',(user['id'],))
    return {'deleted':True}

@app.get('/conversations')
def list_conversations(user=Depends(current_user)):
    with connect() as con: rows=con.execute('SELECT id,title,created_at,updated_at FROM conversations WHERE owner_id=? ORDER BY updated_at DESC',(user['id'],)).fetchall()
    return [dict(r) for r in rows]
@app.post('/conversations')
def create_conversation(payload:ConversationCreate,user=Depends(current_user)):
    cid=str(uuid.uuid4()); stamp=now(); title=payload.title.strip() or 'New conversation'
    with connect() as con: con.execute('INSERT INTO conversations(id,title,messages,created_at,updated_at,owner_id) VALUES(?,?,?,?,?,?)',(cid,title,'[]',stamp,stamp,user['id']))
    return {'id':cid,'title':title,'created_at':stamp,'updated_at':stamp}
@app.get('/conversations/{cid}')
def get_conversation(cid:str,user=Depends(current_user)):
    with connect() as con: row=con.execute('SELECT * FROM conversations WHERE id=? AND owner_id=?',(cid,user['id'])).fetchone()
    if not row: raise HTTPException(404,'Conversation not found')
    data=dict(row); data['messages']=json.loads(data['messages']); return data
@app.post('/conversations/{cid}/messages')
def save_messages(cid:str,payload:MessagesSave,user=Depends(current_user)):
    with connect() as con:
        row=con.execute('SELECT id FROM conversations WHERE id=? AND owner_id=?',(cid,user['id'])).fetchone()
        if not row: raise HTTPException(404,'Conversation not found')
        first_user=next((m.get('content','') for m in payload.messages if m.get('role')=='user'),'New conversation')
        title=first_user.splitlines()[0][:70] or 'New conversation'
        con.execute('UPDATE conversations SET messages=?,title=?,updated_at=? WHERE id=? AND owner_id=?',(json.dumps(payload.messages,ensure_ascii=False),title,now(),cid,user['id']))
    return {'saved':True,'message_count':len(payload.messages)}
@app.delete('/conversations/{cid}')
def delete_conversation(cid:str,user=Depends(current_user)):
    with connect() as con: cur=con.execute('DELETE FROM conversations WHERE id=? AND owner_id=?',(cid,user['id']))
    if not cur.rowcount: raise HTTPException(404,'Conversation not found')
    return {'deleted':True}

@app.post('/attachments')
async def upload_attachment(file:UploadFile=File(...)):
    name=Path(file.filename or 'upload').name; ext=Path(name).suffix.lower()
    allowed={'.png','.jpg','.jpeg','.webp','.pdf','.txt','.md','.csv','.docx','.mp4','.mov','.webm','.mp3','.wav','.m4a','.ogg'}
    if ext not in allowed: raise HTTPException(400,'File type is not supported.')
    content=await file.read()
    if len(content)>MAX_UPLOAD_MB*1024*1024: raise HTTPException(413,f'File exceeds {MAX_UPLOAD_MB} MB limit.')
    file_id=str(uuid.uuid4()); target=UPLOAD_DIR/f'{file_id}{ext}'; target.write_bytes(content); extracted=''
    try:
        if ext in {'.txt','.md','.csv'}: extracted=content.decode('utf-8-sig',errors='replace')[:24000]
        elif ext=='.pdf':
            from pypdf import PdfReader
            import io
            reader=PdfReader(io.BytesIO(content)); extracted='\n'.join((p.extract_text() or '') for p in reader.pages[:30])[:24000]
        elif ext=='.docx':
            from docx import Document
            import io
            doc=Document(io.BytesIO(content)); extracted='\n'.join(p.text for p in doc.paragraphs)[:24000]
    except Exception as exc: raise HTTPException(400,f'Could not read this document: {type(exc).__name__}')
    return {'id':file_id,'filename':name,'size':len(content),'content_type':file.content_type,'stored':True,'extracted_text':extracted,'note':('Text extracted for chat context.' if extracted else 'File stored. Image/video understanding is not enabled in this build.')}

@app.post('/transcribe')
async def transcribe_audio(file:UploadFile=File(...)):
    name=Path(file.filename or 'voice.wav').name
    ext=Path(name).suffix.lower()
    if ext not in {'.mp3','.wav','.m4a','.ogg','.webm'}:
        raise HTTPException(400,'Use an MP3, WAV, M4A, OGG or WEBM audio recording.')
    content=await file.read()
    if len(content)>MAX_UPLOAD_MB*1024*1024:
        raise HTTPException(413,f'Audio exceeds {MAX_UPLOAD_MB} MB limit.')
    api_key=os.getenv('GROQ_API_KEY')
    if not api_key: raise HTTPException(500,'GROQ_API_KEY is missing in backend environment variables.')
    try:
        client=Groq(api_key=api_key)
        result=client.audio.transcriptions.create(
            file=(name,content), model='whisper-large-v3-turbo', response_format='json'
        )
        return {'text':result.text}
    except Exception as exc:
        raise HTTPException(502,f'Voice transcription failed: {type(exc).__name__}') from exc

@app.post('/chat')
def chat(request:ChatRequest):
    api_key=os.getenv('GROQ_API_KEY')
    if not api_key: raise HTTPException(500,'GROQ_API_KEY is missing in backend environment variables.')
    if request.model not in ALLOWED_MODELS: raise HTTPException(400,'That model is not enabled in this app.')
    try:
        client=Groq(api_key=api_key)
        messages=[{'role':'system','content':'You are Nova, a helpful, accurate AI assistant. Explain clearly, use readable Markdown, and be practical.'}]
        messages.extend([m.model_dump() for m in request.messages])
        completion=client.chat.completions.create(model=request.model,messages=messages,temperature=.65,max_completion_tokens=2048)
        return {'reply':completion.choices[0].message.content or 'I could not generate a response.','model':request.model}
    except Exception as exc: raise HTTPException(502,f'Groq request failed: {type(exc).__name__}') from exc
