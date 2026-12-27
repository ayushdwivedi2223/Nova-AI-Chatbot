import os
from pathlib import Path
import requests
import streamlit as st

ROOT=Path(__file__).resolve().parent
API_URL=os.getenv('FASTAPI_URL','http://127.0.0.1:8000').rstrip('/')
MAX_UPLOAD_MB=int(os.getenv('MAX_UPLOAD_MB','20'))
st.set_page_config(page_title='Nova AI',page_icon=str(ROOT/'assets'/'nova_icon.png'),layout='wide',initial_sidebar_state='expanded')

import base64
def image_data_uri(path):
    raw=Path(path).read_bytes()
    return 'data:image/png;base64,'+base64.b64encode(raw).decode('ascii')

NOVA_ICON_URI=image_data_uri(ROOT/'assets'/'nova_icon.png')
NOVA_LOGO_URI=image_data_uri(ROOT/'assets'/'nova_logo_full.png')

# ---------- Session ----------
def init_state():
    defaults={'theme':'Dark','model_choice':'openai/gpt-oss-20b','conversation_id':None,'messages':[],
              'active_view':'Chat','pending_attachments':[],'auth_token':None,'user':None,'guest':False,
              'auth_mode':'signup','auth_error':None,'composer_message':'','voice_draft':'','pending_attachments':[]}
    for k,v in defaults.items():
        if k not in st.session_state: st.session_state[k]=v
init_state()

def auth_headers():
    token=st.session_state.get('auth_token')
    return {'Authorization':f'Bearer {token}'} if token else {}
def api_get(path,**kwargs): return requests.get(f'{API_URL}{path}',headers=auth_headers(),timeout=20,**kwargs)
def api_post(path,**kwargs):
    headers=kwargs.pop('headers',{})
    headers.update(auth_headers())
    return requests.post(f'{API_URL}{path}',headers=headers,timeout=120,**kwargs)
def api_delete(path,**kwargs): return requests.delete(f'{API_URL}{path}',headers=auth_headers(),timeout=20,**kwargs)
def load_conversations():
    if not st.session_state.get('auth_token'): return []
    try:
        r=api_get('/conversations'); r.raise_for_status(); return r.json()
    except Exception: return []
def load_conversation(cid):
    try:
        r=api_get(f'/conversations/{cid}'); r.raise_for_status(); return r.json()
    except Exception as e: st.error(f'Could not load conversation: {e}'); return None
def start_new_chat():
    st.session_state.conversation_id=None; st.session_state.messages=[]; st.session_state.pending_attachments=[]; st.session_state.active_view='Chat'
def enter_guest():
    st.session_state.guest=True; st.session_state.auth_token=None; st.session_state.user={'email':'Guest'}; st.session_state.active_view='Chat'; st.rerun()
def sign_out():
    try:
        if st.session_state.auth_token: api_post('/auth/logout')
    except Exception: pass
    for key in ['auth_token','user','guest']:
        st.session_state[key]=None if key!='guest' else False
    start_new_chat(); st.session_state.auth_mode='signup'; st.rerun()

# ---------- Theme ----------
theme=st.session_state.theme
if theme=='Light':
    vars_css='--bg:#f7f5fc;--sidebar:#ffffff;--panel:#ffffff;--panel-solid:#ffffff;--text:#241b35;--muted:#756b87;--border:rgba(112,78,164,.20);--shadow:rgba(56,35,89,.10);--input:#ffffff;--accent:#8654d8;--accent-strong:#7040c5;'
    bg='radial-gradient(circle at 82% 0%,rgba(211,190,255,.42),transparent 34%),linear-gradient(135deg,#fbfaff 0%,#f2eef9 100%)'
else:
    vars_css='--bg:#090711;--sidebar:#100d1b;--panel:rgba(28,21,47,.92);--panel-solid:#171229;--text:#f5f0ff;--muted:#b7abc9;--border:rgba(183,145,255,.24);--shadow:rgba(0,0,0,.32);--input:#171229;--accent:#b17cff;--accent-strong:#c18aff;'
    bg='radial-gradient(circle at 75% 0%,rgba(103,61,164,.24),transparent 36%),radial-gradient(circle at 10% 85%,rgba(42,73,145,.18),transparent 30%),#090711'

st.markdown(f'''<style>
:root{{{vars_css}color-scheme:{'light' if theme=='Light' else 'dark'};}}
.stApp{{background:{bg}!important;color:var(--text)!important}}
[data-testid="stHeader"], [data-testid="stToolbar"]{{background:transparent!important}}
[data-testid="stSidebar"]{{background:var(--sidebar)!important;border-right:1px solid var(--border)!important}}
[data-testid="stSidebar"] *{{color:var(--text)}}
.block-container{{max-width:1320px;padding-top:1.3rem;padding-bottom:15rem}}
/* Compact Nova composer: transparent, theme-matched, and constrained to the viewport. */
.st-key-nova-composer{{position:fixed!important;left:22rem!important;right:1.25rem!important;bottom:.65rem!important;width:auto!important;max-width:none!important;box-sizing:border-box!important;z-index:1000;background:color-mix(in srgb,var(--bg) 82%,transparent)!important;backdrop-filter:blur(18px);-webkit-backdrop-filter:blur(18px);border:1px solid var(--border)!important;border-radius:18px;padding:.42rem .55rem!important;box-shadow:0 8px 28px var(--shadow);overflow:visible!important}}
.st-key-nova-composer [data-testid="stHorizontalBlock"]{{display:flex!important;align-items:center!important;flex-wrap:nowrap!important;gap:.45rem!important;width:100%!important;min-width:0!important}}
.st-key-nova-composer [data-testid="stHorizontalBlock"]>div{{min-width:0!important;flex-shrink:1!important;box-sizing:border-box!important}}
.st-key-nova-composer [data-testid="stHorizontalBlock"]>div:nth-child(1),.st-key-nova-composer [data-testid="stHorizontalBlock"]>div:nth-child(3),.st-key-nova-composer [data-testid="stHorizontalBlock"]>div:nth-child(4){{flex:0 0 44px!important;width:44px!important;max-width:44px!important}}
.st-key-nova-composer [data-testid="stHorizontalBlock"]>div:nth-child(2){{flex:1 1 0!important;width:0!important;max-width:none!important}}
.st-key-nova-composer [data-testid="stTextInput"]{{margin:0!important;width:100%!important;min-width:0!important}}
.st-key-nova-composer [data-testid="stTextInput"]>div,.st-key-nova-composer [data-testid="stTextInput"]>div>div{{width:100%!important;min-width:0!important;background:transparent!important}}
.st-key-nova-composer [data-testid="stTextInput"] [data-baseweb="input"]{{height:44px!important;min-height:44px!important;width:100%!important;box-sizing:border-box!important;border-radius:999px!important;background:color-mix(in srgb,var(--panel) 24%,transparent)!important;border:1px solid var(--border)!important;box-shadow:none!important;padding:0 14px!important;transition:border-color .18s ease,background .18s ease}}
.st-key-nova-composer [data-testid="stTextInput"] [data-baseweb="input"]:focus-within{{border:1px solid var(--accent)!important;background:color-mix(in srgb,var(--panel) 32%,transparent)!important;box-shadow:0 0 0 2px color-mix(in srgb,var(--accent) 12%,transparent)!important}}
.st-key-nova-composer [data-testid="stTextInput"] input{{font-size:.96rem!important;background:transparent!important;color:var(--text)!important;border:0!important;box-shadow:none!important}}
.st-key-nova-composer [data-testid="stTextInput"] input::placeholder{{color:var(--muted)!important;opacity:1}}
.st-key-nova-composer [data-testid="stTextArea"]{{margin:0!important;width:100%!important;min-width:0!important}}
.st-key-nova-composer [data-testid="stTextArea"]>div,.st-key-nova-composer [data-testid="stTextArea"]>div>div{{width:100%!important;min-width:0!important;background:transparent!important}}
.st-key-nova-composer [data-testid="stTextArea"] [data-baseweb="textarea"]{{height:auto!important;min-height:46px!important;width:100%!important;box-sizing:border-box!important;border-radius:18px!important;background:color-mix(in srgb,var(--panel) 24%,transparent)!important;border:1px solid var(--border)!important;box-shadow:none!important;padding:0 14px!important;overflow:hidden!important;align-items:stretch!important}}
.st-key-nova-composer [data-testid="stTextArea"] [data-baseweb="textarea"]:focus-within{{border:1px solid var(--accent)!important;background:color-mix(in srgb,var(--panel) 32%,transparent)!important;box-shadow:0 0 0 2px color-mix(in srgb,var(--accent) 12%,transparent)!important}}
.st-key-nova-composer [data-testid="stTextArea"] textarea{{height:auto!important;min-height:44px!important;max-height:180px!important;resize:none!important;overflow-y:hidden!important;padding:11px 0!important;line-height:1.4!important;font-size:.96rem!important;background:transparent!important;color:var(--text)!important;border:0!important;box-shadow:none!important}}
.st-key-nova-composer [data-testid="stTextArea"] textarea::placeholder{{color:var(--muted)!important;opacity:1}}
.st-key-nova-composer [data-testid="stPopover"]{{flex:0 0 44px!important;width:44px!important;max-width:44px!important}}
.st-key-nova-composer [data-testid="stPopover"]>button{{height:44px!important;width:44px!important;min-width:44px!important;border-radius:50%!important;font-size:1.05rem!important;padding:0!important;justify-content:center!important}}
/* Keep the attachment popover, but remove its decorative dropdown chevron beside +. */
.st-key-nova-composer [data-testid="stPopover"]>button svg{{display:none!important}}
.st-key-nova-composer [data-testid="stButton"]{{flex:0 0 44px!important;width:44px!important;max-width:44px!important}}
.st-key-nova-composer [data-testid="stButton"]>button{{height:44px!important;width:44px!important;min-width:44px!important;border-radius:50%!important;padding:0!important;font-size:1.1rem!important;justify-content:center!important}}
.st-key-nova-composer [data-testid="stVerticalBlock"]{{gap:.18rem!important}}
@media(max-width:900px){{.st-key-nova-composer{{left:.55rem!important;right:.55rem!important;bottom:.45rem!important;padding:.36rem!important;border-radius:15px}}.st-key-nova-composer [data-testid="stHorizontalBlock"]{{gap:.28rem!important}}.st-key-nova-composer [data-testid="stHorizontalBlock"]>div:nth-child(1),.st-key-nova-composer [data-testid="stHorizontalBlock"]>div:nth-child(3),.st-key-nova-composer [data-testid="stHorizontalBlock"]>div:nth-child(4){{flex-basis:40px!important;width:40px!important;max-width:40px!important}}.st-key-nova-composer [data-testid="stPopover"]{{flex-basis:40px!important;width:40px!important;max-width:40px!important}}.st-key-nova-composer [data-testid="stPopover"]>button,.st-key-nova-composer [data-testid="stButton"]>button{{width:40px!important;min-width:40px!important;height:40px!important}}.st-key-nova-composer [data-testid="stTextInput"] [data-baseweb="input"]{{height:40px!important;min-height:40px!important}}.st-key-nova-composer [data-testid="stTextArea"] [data-baseweb="textarea"]{{height:auto!important;min-height:42px!important}}.st-key-nova-composer [data-testid="stTextArea"] textarea{{height:auto!important;min-height:40px!important;max-height:160px!important}}.block-container{{padding-bottom:8rem}}}}
.nova-brand{{display:flex;align-items:center;gap:12px;padding:8px 0 16px}}
.nova-mark{{width:48px;height:48px;border-radius:15px;display:grid;place-items:center;overflow:hidden;background:radial-gradient(circle,#2b164b,#10091d);border:1px solid rgba(190,130,255,.38);box-shadow:0 8px 28px rgba(151,99,255,.32)}}
.nova-mark img{{width:100%;height:100%;object-fit:contain;padding:3px}}
.nova-auth-logo{{width:min(190px,58%);height:auto;display:block;margin:0 auto 12px;object-fit:contain;background:transparent;border:0;box-shadow:none;mix-blend-mode:screen;filter:drop-shadow(0 8px 24px rgba(159,91,255,.20))}}
.nova-title{{font-size:1.35rem;font-weight:800}}.nova-sub{{color:var(--muted);font-size:.83rem}}
.welcome{{padding:2.2rem .2rem 1.7rem;text-align:center;background:transparent;border:0;box-shadow:none}}
.welcome .eyebrow{{display:inline-block;color:var(--accent);font-size:.78rem;font-weight:800;letter-spacing:.10em;margin-bottom:.5rem}}
.welcome h1{{font-size:clamp(2.5rem,6vw,4.5rem);font-weight:850;letter-spacing:-2px;margin:.15rem 0 .35rem;color:var(--text)}}
.gradient{{background:linear-gradient(90deg,#70c9ff,#a88aff,#e28af1);-webkit-background-clip:text;background-clip:text;color:transparent}}
.welcome p{{color:var(--muted);font-size:1.04rem;margin:0}}
/* Nova theme focus system: override Streamlit/BaseWeb default red focus accents everywhere. */
*:focus{{outline:none!important}}
*:focus-visible{{outline:2px solid var(--accent)!important;outline-offset:2px!important}}
[data-baseweb]{{--focus:var(--accent)!important;--border-focus:var(--accent)!important}}
[data-baseweb='input'],[data-baseweb='textarea']{{border-color:var(--border)!important;box-shadow:none!important}}
[data-baseweb='input']:focus-within,[data-baseweb='textarea']:focus-within{{border:1px solid var(--accent)!important;box-shadow:0 0 0 2px color-mix(in srgb,var(--accent) 15%,transparent)!important}}
/* Streamlit text area: style both the outer BaseWeb shell and the textarea itself. */
div[data-testid="stTextArea"]{{background:transparent!important}}
div[data-testid="stTextArea"] label{{color:var(--muted)!important}}
div[data-testid="stTextArea"] [data-baseweb="textarea"]{{background:var(--input)!important;border:1px solid var(--border)!important;border-radius:17px!important;box-shadow:none!important;outline:none!important;overflow:hidden;transition:border-color .18s ease,box-shadow .18s ease}}
div[data-testid="stTextArea"] [data-baseweb="textarea"]:focus-within{{border:1px solid var(--accent)!important;box-shadow:0 0 0 2px color-mix(in srgb,var(--accent) 18%,transparent)!important}}
div[data-testid="stTextArea"] textarea{{background:transparent!important;color:var(--text)!important;border:0!important;outline:0!important;box-shadow:none!important;border-radius:17px!important;min-height:42px!important;max-height:132px!important;resize:none!important;overflow-y:auto!important;line-height:1.4!important;padding-top:10px!important;padding-bottom:10px!important}}
div[data-testid="stTextArea"] textarea::placeholder{{color:var(--muted)!important;opacity:1}}
/* Remove Streamlit's extra bright wrapper/outline around the composer. */
div[data-testid="stTextArea"]>div,div[data-testid="stTextArea"]>div>div{{background:transparent!important;box-shadow:none!important}}
[data-testid="stPopover"] button{{border:1px solid var(--border)!important;border-radius:13px!important;background:var(--panel)!important;color:var(--text)!important}}
/* Force all primary actions to use Nova's violet gradient (not Streamlit red). */
button[kind="primary"],div[data-testid="stButton"] button[kind="primary"],div[data-testid="stFormSubmitButton"] button{{background:linear-gradient(135deg,#8055df 0%,#a65de8 55%,#c16bea 100%)!important;color:#fff!important;border:1px solid rgba(205,166,255,.28)!important;border-radius:14px!important;box-shadow:0 7px 20px rgba(139,83,220,.22)!important}}
button[kind="primary"]:hover,div[data-testid="stButton"] button[kind="primary"]:hover,div[data-testid="stFormSubmitButton"] button:hover{{filter:brightness(1.08);border-color:var(--accent-strong)!important}}
[data-testid="stChatMessage"]{{background:var(--panel)!important;border:1px solid var(--border)!important;border-radius:17px;padding:.6rem .9rem}}
[data-testid="stChatMessage"] p,[data-testid="stChatMessage"] li{{color:var(--text)!important}}
[data-testid="stBottom"],[data-testid="stBottom"]>div{{background:transparent!important}}
div.stButton>button{{border:1px solid var(--border);border-radius:12px;background:var(--panel);color:var(--text)}}
div.stButton>button:hover{{border-color:var(--accent);color:var(--text)}}
[data-testid="stFileUploader"] section{{background:var(--panel)!important;border:1px dashed var(--border)!important;border-radius:14px!important}}
[data-testid="stCameraInput"]{{background:var(--panel)!important}}
.auth-hero{{max-width:720px;margin:3.5vh auto 1.2rem;padding:0 1rem;text-align:center;background:transparent!important;border:0!important;box-shadow:none!important}}
.auth-hero h1{{margin:.35rem 0!important;font-size:clamp(2rem,4vw,3rem)!important}}
.auth-hero .small-muted{{font-size:1rem!important}}
.small-muted{{color:var(--muted);font-size:.82rem;line-height:1.5}}
.nova-composer-divider{{height:1px;background:linear-gradient(90deg,transparent,var(--border),transparent);margin:1.2rem 0 .9rem}}
/* Auth inputs and tabs follow the selected theme too. */
[data-testid="stTextInput"] [data-baseweb="input"]{{background:var(--input)!important;border:1px solid var(--border)!important;border-radius:12px!important;box-shadow:none!important}}
[data-testid="stTextInput"] input{{background:transparent!important;color:var(--text)!important;border:0!important;outline:0!important;box-shadow:none!important;border-radius:12px!important}}
[data-testid="stTextInput"] [data-baseweb="input"]:focus-within{{border:1px solid var(--accent)!important;box-shadow:0 0 0 2px color-mix(in srgb,var(--accent) 16%,transparent)!important}}
[data-testid="stTextInput"] label,[data-testid="stForm"] label{{color:var(--muted)!important}}
.stTabs [data-baseweb="tab-list"]{{gap:8px;border-bottom:1px solid var(--border)}}
.stTabs [data-baseweb="tab"]{{color:var(--muted)!important}}
.stTabs [aria-selected="true"]{{color:var(--accent)!important}}
.stTabs [data-baseweb="tab-highlight"]{{background:var(--accent)!important}}
.stTabs [data-baseweb="tab-border"]{{background:var(--border)!important}}
.stTabs button{{outline:0!important;box-shadow:none!important}}
.stTabs button:focus,.stTabs button:focus-visible{{color:var(--accent)!important;outline:0!important;box-shadow:none!important}}
button:focus:not(:focus-visible){{outline:0!important;box-shadow:none!important}}
button[kind="primary"]:focus-visible{{outline:2px solid var(--accent-strong)!important;outline-offset:3px!important}}
@media(max-width:700px){{.block-container{{padding-top:.8rem}}.welcome{{padding:1.4rem .1rem}}}}
.premium-card{{padding:14px 14px 10px;border:1px solid var(--border);border-radius:15px;background:linear-gradient(145deg,rgba(142,91,220,.14),rgba(193,106,234,.06));margin:4px 0 10px}}
.premium-kicker{{font-size:.68rem;letter-spacing:1.5px;font-weight:800;color:var(--accent);margin-bottom:7px}}
.premium-title{{font-size:1rem;font-weight:750;color:var(--text);margin-bottom:5px}}
.premium-copy{{font-size:.78rem;line-height:1.45;color:var(--muted)}}
</style>''',unsafe_allow_html=True)

# ---------- First-visit signup / login gate ----------
if not st.session_state.auth_token and not st.session_state.guest:
    st.markdown(f'<div class="auth-hero"><img class="nova-auth-logo" src="{NOVA_LOGO_URI}" alt="Nova AI"><h1>Welcome to <span class="gradient">Nova AI</span></h1><p class="small-muted">Your intelligent workspace starts here.</p></div>',unsafe_allow_html=True)
    left,center,right=st.columns([1,2,1])
    with center:
        st.write('')
        mode_tabs=st.tabs(['Create account','Sign in'])
        with mode_tabs[0]:
            with st.form('signup_form'):
                email=st.text_input('Email address',key='signup_email')
                password=st.text_input('Password (at least 8 characters)',type='password',key='signup_password')
                confirm=st.text_input('Confirm password',type='password',key='signup_confirm')
                submit=st.form_submit_button('Create account',use_container_width=True,type='primary')
            if submit:
                if password!=confirm: st.error('Passwords do not match.')
                elif len(password)<8: st.error('Use at least 8 characters for your password.')
                else:
                    try:
                        r=requests.post(f'{API_URL}/auth/register',json={'email':email,'password':password},timeout=20)
                        r.raise_for_status(); data=r.json(); st.session_state.auth_token=data['token']; st.session_state.user=data['user']; st.session_state.guest=False; st.rerun()
                    except requests.RequestException as e:
                        try: st.error(e.response.json().get('detail','Could not create account.'))
                        except Exception: st.error(f'Could not reach Nova API at {API_URL}. Start the backend first.')
        with mode_tabs[1]:
            with st.form('login_form'):
                email=st.text_input('Email address',key='login_email')
                password=st.text_input('Password',type='password',key='login_password')
                submit=st.form_submit_button('Sign in',use_container_width=True,type='primary')
            if submit:
                try:
                    r=requests.post(f'{API_URL}/auth/login',json={'email':email,'password':password},timeout=20)
                    r.raise_for_status(); data=r.json(); st.session_state.auth_token=data['token']; st.session_state.user=data['user']; st.session_state.guest=False; st.rerun()
                except requests.RequestException as e:
                    try: st.error(e.response.json().get('detail','Sign in failed.'))
                    except Exception: st.error(f'Could not reach Nova API at {API_URL}. Start the backend first.')
        st.markdown('<div style="text-align:center;margin:1rem 0;color:var(--muted)">────────── or ──────────</div>',unsafe_allow_html=True)
        if st.button('Continue as guest',use_container_width=True): enter_guest()
        st.caption('Guest chats stay in this browser session and are not saved to an account. Create an account to keep chat history.')
    st.stop()

# ---------- Sidebar ----------
with st.sidebar:
    top1,top2=st.columns([5,1])
    with top1: st.markdown(f'<div class="nova-brand"><div class="nova-mark"><img src="{NOVA_ICON_URI}" alt="Nova AI logo"></div><div><div class="nova-title">Nova AI</div><div class="nova-sub">Your intelligent workspace</div></div></div>',unsafe_allow_html=True)
    with top2:
        with st.popover('⋮',use_container_width=True):
            st.markdown('#### Appearance')
            st.selectbox('Theme',['Dark','Light'],key='theme')
            st.divider()
            st.markdown('#### Account')
            if st.session_state.guest:
                st.caption('You are using Nova AI as a guest.')
                if st.button('Create account / Sign in',use_container_width=True):
                    st.session_state.guest=False; st.session_state.auth_mode='signup'; st.rerun()
            else:
                st.caption(st.session_state.user.get('email','Signed in'))
                if st.button('Log out',use_container_width=True): sign_out()
    st.divider()
    if st.button('＋  New chat',use_container_width=True): start_new_chat(); st.rerun()
    st.markdown('#### Workspace')
    if st.button('▤  Chat history',use_container_width=True): st.session_state.active_view='History'; st.rerun()
    if st.button('⚙️  Settings',use_container_width=True): st.session_state.active_view='Settings'; st.rerun()
    st.divider(); st.markdown('#### Recent conversations')
    conversations=load_conversations()
    if conversations:
        for item in conversations[:8]:
            title=item.get('title') or 'New conversation'; label=title[:27]+('…' if len(title)>27 else '')
            if st.button('💬  '+label,key='history_'+item['id'],use_container_width=True):
                data=load_conversation(item['id'])
                if data: st.session_state.conversation_id=item['id']; st.session_state.messages=data.get('messages',[]); st.session_state.active_view='Chat'; st.rerun()
    elif st.session_state.guest: st.caption('Sign in to save and revisit conversations.')
    else: st.caption('Your saved chats will appear here.')
    st.divider()
    st.markdown('''
    <div class="premium-card">
      <div class="premium-kicker">✦ NOVA AI</div>
      <div class="premium-title">Upgrade to Premium</div>
      <div class="premium-copy">Unlock more possibilities. Premium features are coming soon.</div>
    </div>
    ''', unsafe_allow_html=True)
    if st.button('✦  Upgrade to Premium', key='upgrade_premium', use_container_width=True, type='primary'):
        st.info('Nova AI Premium is coming soon. Payments and premium features are not enabled yet.')

# ---------- Views ----------
view=st.session_state.active_view
if view=='History':
    if st.button('← Back to chat', key='history_back_to_chat'):
        st.session_state.active_view='Chat'; st.rerun()
    st.title('Chat history')
    if st.session_state.guest: st.info('Chat history is available after creating an account or signing in.')
    items=load_conversations()
    for item in items:
        c1,c2,c3=st.columns([6,2,1])
        with c1: st.markdown('**'+(item.get('title') or 'New conversation')+'**'); st.caption(item.get('updated_at',''))
        with c2:
            if st.button('Open',key='open_'+item['id']):
                data=load_conversation(item['id'])
                if data: st.session_state.conversation_id=item['id']; st.session_state.messages=data.get('messages',[]); st.session_state.active_view='Chat'; st.rerun()
        with c3:
            if st.button('🗑️',key='del_'+item['id']):
                try: api_delete(f"/conversations/{item['id']}").raise_for_status(); st.rerun()
                except Exception as e: st.error(f'Could not delete chat: {e}')
elif view=='Settings':
    if st.button('← Back to chat', key='settings_back_to_chat'):
        st.session_state.active_view='Chat'; st.rerun()
    st.title('Settings'); st.caption('Customize your Nova AI workspace.')
    st.selectbox('Default AI model',['openai/gpt-oss-20b','openai/gpt-oss-120b','qwen/qwen3.8-27b'],key='model_choice')
    st.info('Theme selection is available from the three-dot menu in the sidebar.')
    if st.button('Clear current conversation'): start_new_chat(); st.rerun()
else:
    # Keep the brand heading natural on the page; no enclosing hero card.
    if not st.session_state.messages:
        st.markdown('<div class="welcome"><div class="eyebrow">✦ GROQ-POWERED AI WORKSPACE</div><h1>Meet <span class="gradient">Nova AI</span></h1><p>Think clearly. Create boldly. Build something extraordinary.</p></div>',unsafe_allow_html=True)
    for msg in st.session_state.messages:
        with st.chat_message(msg['role']):
            st.markdown(msg['content'])
            for meta in msg.get('attachments',[]): st.caption('📎 '+meta.get('filename','Attachment'))

    # ChatGPT-style single-row composer: attachment menu, message field, mic, send.
    if st.session_state.get('voice_draft'):
        st.session_state['composer_message'] = st.session_state.pop('voice_draft')
    if st.session_state.get('composer_retry'):
        st.session_state['composer_message'] = st.session_state.pop('composer_retry')

    def queue_composer_message():
        st.session_state['pending_prompt'] = st.session_state.get('composer_message', '').strip()
        st.session_state['pending_submit'] = True
        st.session_state['composer_message'] = ''

    with st.container(key='nova-composer'):
        plus_col, input_col, mic_col, send_col = st.columns([0.55, 7.6, 0.55, 0.55], vertical_alignment='center', gap='small')
        with plus_col:
            with st.popover('＋', use_container_width=True):
                st.markdown('#### Add to Nova')
                uploaded = st.file_uploader(
                    'Add photos & files', accept_multiple_files=True,
                    type=['png','jpg','jpeg','webp','pdf','txt','md','csv','docx','mp4','mov','webm','mp3','wav','m4a','ogg'],
                    help=f'Maximum {MAX_UPLOAD_MB} MB per file.',
                    key='nova_file_picker'
                )
                if uploaded:
                    st.session_state.pending_attachments = uploaded
                    st.caption(f'{len(uploaded)} file(s) ready to attach.')
                camera_photo = st.camera_input('Take photo', key='nova_camera_picker')
                if camera_photo:
                    st.session_state.camera_attachment = camera_photo
                    st.caption('Camera photo ready to attach.')
                st.caption('Supported: images, PDFs, documents, audio and video.')
        with input_col:
            st.text_area(
                'Message Nova AI', key='composer_message',
                placeholder='Message Nova AI…', label_visibility='collapsed',
                height=46,
            )
        with mic_col:
            with st.popover('🎙', use_container_width=True):
                st.markdown('#### Voice message')
                audio_clip = st.audio_input('Record your message', key='nova_audio_input')
                if audio_clip and st.button('Transcribe', key='nova_transcribe', use_container_width=True):
                    try:
                        tr = requests.post(
                            f'{API_URL}/transcribe',
                            files={'file': (audio_clip.name or 'voice.wav', audio_clip.getvalue(), audio_clip.type or 'audio/wav')},
                            timeout=120
                        )
                        tr.raise_for_status()
                        st.session_state.voice_draft = tr.json().get('text', '')
                        st.rerun()
                    except requests.RequestException as e:
                        try: st.error(e.response.json().get('detail', 'Voice transcription failed.'))
                        except Exception: st.error('Could not transcribe audio. Check backend and Groq API key.')
        with send_col:
            st.button('➤', key='nova_send_button', type='primary', use_container_width=True,
                      help='Send message', on_click=queue_composer_message)

        # Auto-grow textarea and keyboard shortcuts. The JS runs in the parent
        # Streamlit document so it can resize the actual textarea and click Send.
        import streamlit.components.v1 as components
        components.html(
            '''<script>
            (() => {
              try {
                const doc = window.parent.document;
                const selector = '.st-key-nova-composer textarea';
                const maxHeight = () => window.parent.matchMedia('(max-width: 900px)').matches ? 160 : 180;

                const resizeComposer = (ta) => {
                  if (!ta || !ta.matches(selector)) return;
                  const max = maxHeight();
                  ta.style.setProperty('height', 'auto', 'important');
                  const nextHeight = Math.min(Math.max(ta.scrollHeight, 44), max);
                  ta.style.setProperty('height', nextHeight + 'px', 'important');
                  ta.style.setProperty('max-height', max + 'px', 'important');
                  ta.style.setProperty('overflow-y', ta.scrollHeight > max ? 'auto' : 'hidden', 'important');

                  const shell = ta.closest('[data-baseweb="textarea"]');
                  if (shell) {
                    shell.style.setProperty('height', nextHeight + 'px', 'important');
                    shell.style.setProperty('min-height', '44px', 'important');
                    shell.style.setProperty('overflow', 'hidden', 'important');
                  }
                  const widget = ta.closest('[data-testid="stTextArea"]');
                  if (widget) widget.style.setProperty('height', 'auto', 'important');
                };

                const attachAutoGrow = () => {
                  doc.querySelectorAll(selector).forEach((ta) => {
                    resizeComposer(ta);
                    if (ta.dataset.novaGrowBound === '1') return;
                    ta.dataset.novaGrowBound = '1';
                    ta.addEventListener('input', () => requestAnimationFrame(() => resizeComposer(ta)));
                    ta.addEventListener('keyup', () => requestAnimationFrame(() => resizeComposer(ta)));
                    ta.addEventListener('paste', () => setTimeout(() => resizeComposer(ta), 0));
                  });
                };

                attachAutoGrow();

                if (!doc.documentElement.dataset.novaEnterHandler) {
                  doc.documentElement.dataset.novaEnterHandler = '1';
                  doc.addEventListener('keydown', (event) => {
                    const target = event.target;
                    if (!target || target.tagName !== 'TEXTAREA' || !target.matches(selector)) return;
                    if (event.key !== 'Enter' || event.shiftKey || event.isComposing) return;

                    // Enter and Ctrl+Enter send; Shift+Enter inserts a newline.
                    event.preventDefault();
                    event.stopPropagation();
                    event.stopImmediatePropagation();

                    // Blur commits the latest textarea value to Streamlit state
                    // before the button callback reads session_state.
                    target.blur();
                    requestAnimationFrame(() => {
                      setTimeout(() => {
                        const composer = doc.querySelector('.st-key-nova-composer');
                        const sendButton = composer && composer.querySelector('.st-key-nova_send_button button');
                        if (sendButton && !sendButton.disabled) sendButton.click();
                      }, 140);
                    });
                  }, true);
                }

                if (!doc.documentElement.dataset.novaGrowObserver) {
                  doc.documentElement.dataset.novaGrowObserver = '1';
                  new MutationObserver(() => attachAutoGrow()).observe(doc.body, {childList:true,subtree:true});
                }
                window.parent.addEventListener('resize', attachAutoGrow);
              } catch (error) {
                // The visible Send button remains available if browser isolation blocks this helper.
              }
            })();
            </script>''', height=0,
        )

        ready_files = len(st.session_state.get('pending_attachments', [])) + (1 if st.session_state.get('camera_attachment') else 0)
        if ready_files:
            st.caption(f'📎 {ready_files} attachment(s) ready')

    send_clicked = bool(st.session_state.pop('pending_submit', False))
    prompt = st.session_state.pop('pending_prompt', '') if send_clicked else ''
    if send_clicked and (prompt.strip() or st.session_state.get('pending_attachments') or st.session_state.get('camera_attachment')):
        new_messages=st.session_state.messages.copy()
        uploaded_files=list(st.session_state.get('pending_attachments',[]))
        camera_file=st.session_state.get('camera_attachment')
        if camera_file: uploaded_files.append(camera_file)
        file_refs=[]; context_parts=[]; response=None
        try:
            for f in uploaded_files:
                filename=getattr(f,'name',None) or 'camera_photo.jpg'
                mime=getattr(f,'type',None) or 'image/jpeg'
                r=requests.post(f'{API_URL}/attachments',files={'file':(filename,f.getvalue(),mime)},timeout=90)
                r.raise_for_status(); meta=r.json(); file_refs.append(meta)
                if meta.get('extracted_text'):
                    context_parts.append(f"\n\n[Attached file: {filename}]\n{meta['extracted_text'][:18000]}")
            base_prompt = prompt.strip() or 'Please analyze the attached file(s).'
            user_content=base_prompt+(('\n\nAttached document content:\n'+'\n'.join(context_parts)) if context_parts else '')
            user_message={'role':'user','content':user_content,'attachments':file_refs}
            new_messages.append(user_message)
            if st.session_state.auth_token and not st.session_state.conversation_id:
                cr=api_post('/conversations',json={'title':prompt[:70] or 'Attached files'})
                cr.raise_for_status(); st.session_state.conversation_id=cr.json()['id']
            with st.chat_message('user'):
                st.markdown(prompt.strip() or 'Please analyze the attached file(s).')
                for meta in file_refs: st.caption('📎 '+meta.get('filename','Attachment'))
            with st.chat_message('assistant'):
                placeholder=st.empty()
                with st.spinner('Nova is thinking…'):
                    response=api_post('/chat',json={
                        'messages':[{'role':m['role'],'content':m['content']} for m in new_messages[-40:]],
                        'model':st.session_state.get('model_choice','openai/gpt-oss-20b')})
                    response.raise_for_status(); answer=response.json()['reply']
                placeholder.markdown(answer)
            new_messages.append({'role':'assistant','content':answer})
            st.session_state.messages=new_messages
            if st.session_state.auth_token and st.session_state.conversation_id:
                save=api_post(f"/conversations/{st.session_state.conversation_id}/messages",json={'messages':new_messages})
                save.raise_for_status()
            st.session_state.pending_attachments=[]
            st.session_state.camera_attachment=None
            st.rerun()
        except requests.exceptions.ConnectionError:
            st.session_state['composer_retry']=prompt
            st.error(f'Cannot reach Nova API at {API_URL}. Start FastAPI or check FASTAPI_URL.')
        except requests.exceptions.Timeout:
            st.session_state['composer_retry']=prompt
            st.error('The request timed out. Please try again.')
        except requests.exceptions.HTTPError as e:
            st.session_state['composer_retry']=prompt
            try: detail=response.json().get('detail',str(e)) if response is not None else str(e)
            except Exception: detail=str(e)
            st.error(f'Nova API error: {detail}')
        except Exception as e:
            st.session_state['composer_retry']=prompt
            st.error(f'Could not complete the request: {e}')
    elif send_clicked:
        st.warning('Type a message or attach a file first.')
