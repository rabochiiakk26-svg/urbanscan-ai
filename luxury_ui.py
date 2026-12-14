"""Luxury Burgundy interface for UrbanScan AI v5; no API or database changes."""
from pathlib import Path
from html import escape
import base64
import streamlit as st
import urban_workspace as workspace
from home_features import STEPS, FEATURES, ICONS

PAGES = ('home','analysis','visualization','report','account','about','team','architect','materials','gallery')
LABELS = {
 'home': ('Басты бет','Главная','Home'), 'analysis': ('Талдау','Анализ','Analysis'),
 'visualization': ('Визуализация','Визуализация','Visualization'), 'report': ('Бюджет және есеп','Бюджет и отчёт','Budget & report'),
 'account': ('Жеке кабинет','Личный кабинет','Account'), 'about': ('Жоба туралы','О проекте','About'), 'team': ('Команда','Команда','Team'),
 'architect': ('AI Architect','AI Architect','AI Architect'),
 'tag': ('СӘУЛЕТ · УРБАНИСТИКА · ЖАСАНДЫ ИНТЕЛЛЕКТ','АРХИТЕКТУРА · УРБАНИСТИКА · ИИ','ARCHITECTURE · URBANISM · AI'),
 'headline': ('Қаланы жаңаша','Взгляните на город','See the city'),
 'accent': ('таныңыз.','по-новому.','differently.'),
 'intro': ('Қалалық кеңістікті фотосурет арқылы зерттеп, оның мәселелерін анықтаңыз және адамға жайлы орта үшін жаңа архитектуралық шешімдер жасаңыз.', 'Исследуйте городскую среду по фотографии, выявляйте её проблемы и создавайте архитектурные решения для комфортного пространства.', 'Explore urban spaces through photographs, identify visible issues and develop architectural ideas for more livable places.'),
 'start': ('Талдауды бастау','Начать анализ','Start analysis'), 'ask': ('AI Architect ашу','Открыть AI Architect','Open AI Architect'),
 'criteria': ('Талдау бағыттары','Критерии анализа','Assessment criteria'),
 'steps': ('Жүйе қалай жұмыс істейді?','Как работает система?','How it works'),
 'step_intro': ('Фотосуреттен архитектуралық шешімге дейін.','От фотографии до архитектурного решения.','From a photograph to architectural ideas.'),
 'features': ('Платформаның мүмкіндіктері','Возможности платформы','Platform features'),
 'feature_intro': ('Қалалық ортаны зерттеуге және жақсартуға арналған алты құрал.','Шесть инструментов для исследования и улучшения городской среды.','Six tools to explore and improve urban spaces.'),
 'explore': ('Визуализацияға өту','Открыть визуализацию','Open visualization'),
 'budget': ('Бюджет пен есепті ашу','Открыть бюджет и отчёт','Open budget & report'),
 'note': ('ЖИ талдауы мен визуализациясы — алдын ала ұсыныстар. Олар кәсіби сараптаманы алмастырмайды.', 'ИИ-анализ и визуализация носят предварительный характер и не заменяют профессиональную экспертизу.', 'AI assessments and visualizations are preliminary and do not replace professional expertise.'),
 'kicker': ('ARCHIQueens / АЖиОЗ-25-4','ARCHIQueens / АЖиОЗ-25-4','ARCHIQueens / АЖиОЗ-25-4'),
}
NAV_ICONS = dict(zip(PAGES,('home','center_focus_strong','image','calculate','account_circle','info','group','auto_awesome')))
CRITERIA_ICONS = {
 'green':'<path d="M20 4C9 4 4 9 4 16c0 3 2 4 4 4 7 0 12-5 12-16ZM4 20 15 9"/>',
 'access':'<circle cx="12" cy="4" r="2"/><path d="M12 8v7h6l3 5M12 10h7M9 10a7 7 0 1 0 8 10"/>',
 'comfort':'<path d="M5 13V9a3 3 0 0 1 3-3h8a3 3 0 0 1 3 3v4M5 13a2 2 0 0 0-3 2v4h20v-4a2 2 0 0 0-3-2v3H5ZM5 19v3m14-3v3"/>',
 'safety':'<path d="m12 2 9 4v6c0 5-4 8-9 10-5-2-9-5-9-10V6Z M8 12l3 3 5-6"/>',
}
STEP_ICONS = ('<rect x="3" y="4" width="18" height="16" rx="2"/><circle cx="8" cy="9" r="2"/><path d="m3 17 5-5 4 4 4-5 5 6"/>', '<rect x="5" y="5" width="14" height="14" rx="3"/><path d="M9 2v3m6-3v3M9 19v3m6-3v3M2 9h3m-3 6h3m14-6h3m-3 6h3M9 15l3-7 3 7m-5-2h4"/>','<path d="m12 3 10 5-10 5L2 8ZM2 12l10 5 10-5M2 16l10 5 10-5"/>')
LOGO = '<svg viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round" aria-hidden="true"><path d="M3 42h42M7 42V24l9-5v23M16 42V11l12-7v38M28 42V17l12 6v19M21 17v4m0 5v4m0 5v4M33 26v4m0 5v4M11 28v5"/></svg>'

def idx():
    return {'KZ':0,'RU':1,'EN':2}.get(st.session_state.get('lang','KZ'),0)

def txt(key):
    return workspace.tr(key) if key in ('materials','gallery') else LABELS[key][idx()]

def e(s):
    return escape(str(s),quote=True)

def svg(path):
    return '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'+path+'</svg>'

def set_language(lang):
    if lang in ('KZ','RU','EN'):
        st.session_state.lang=lang
        st.session_state.pop('nav_widget',None)
        st.session_state.pop('address_widget',None)

def inject_styles():
    st.markdown(CSS,unsafe_allow_html=True)
    st.markdown(RESPONSIVE + (DARK if st.session_state.get('urban_dark',False) else ''),unsafe_allow_html=True)
    photo=Path(__file__).resolve().parent/'assets'/'background.jpg'
    try:
        if photo.stat().st_size > 12*1024*1024:
            return
        data=base64.b64encode(photo.read_bytes()).decode('ascii')
    except OSError:
        return
    st.markdown('<style>.lux-hero{background-image:linear-gradient(90deg,#40101f 0%,rgba(64,16,31,.94) 35%,rgba(64,16,31,.46) 72%,rgba(64,16,31,.27)),url(data:image/jpeg;base64,'+data+')!important;background-size:cover!important;background-position:center!important;}</style>',unsafe_allow_html=True)


def toggle_theme():
    st.session_state.urban_dark=not st.session_state.get('urban_dark',False)

NAV_ORDER=('home','analysis','visualization','report','materials','gallery','about','team','account','architect')
NAV_ICONS.update({'materials':'construction','gallery':'collections'})

def nav_buttons(set_page,prefix):
    for page in NAV_ORDER:
        st.button(txt(page),icon=':material/'+NAV_ICONS[page]+':',key=prefix+page,type='primary' if st.session_state.get('page','home')==page else 'secondary',on_click=set_page,args=(page,),use_container_width=prefix=='mobile_v6_')

def render_header(tr,set_page,languages):
    inject_styles()
    with st.sidebar:
        with st.container(key='lux_mobile'):
            st.markdown('<div class="lux-brand">'+LOGO+'<div class="lux-wordmark">UrbanScan AI</div></div>',unsafe_allow_html=True)
            st.caption(workspace.tr('menu'))
            nav_buttons(set_page,'mobile_v6_')
    with st.container(key='lux_header'):
        with st.container(horizontal=True,horizontal_alignment='distribute',vertical_alignment='center',key='lux_brandrow'):
            st.markdown('<div class="lux-brand">'+LOGO+'<div><div class="lux-wordmark">UrbanScan AI</div><div class="lux-brandline">ARCHIQueens · АЖиОЗ-25-4</div></div></div>',unsafe_allow_html=True)
            with st.container(horizontal=True,width='content',gap=None,key='lux_language'):
                for lang in languages:
                    st.button(lang,key='lux_lang_'+lang,type='primary' if st.session_state.get('lang','KZ')==lang else 'secondary',on_click=set_language,args=(lang,))
                st.button(workspace.tr('light' if st.session_state.get('urban_dark',False) else 'dark'),key='lux_theme',icon=':material/'+('light_mode' if st.session_state.get('urban_dark',False) else 'dark_mode')+':',on_click=toggle_theme)
        with st.container(horizontal=True,gap=None,key='lux_nav'):
            nav_buttons(set_page,'lux_nav_')
        st.markdown('<div class="lux-mobile-hint">☰ '+e(workspace.tr('menu'))+' — UrbanScan AI</div>',unsafe_allow_html=True)


def section(n,title,subtitle):
    st.markdown(f'<div class="lux-section"><span class="lux-index">{n} / URBANSCAN AI</span><h2>{e(title)}</h2><p>{e(subtitle)}</p></div>',unsafe_allow_html=True)


def render_home(tr,set_page):
    i=idx()
    criteria=''.join(f'<div class="lux-criterion">{svg(path)}<span>{e(tr(key))}</span></div>' for key,path in CRITERIA_ICONS.items())
    st.markdown(f'<section class="lux-hero"><div class="lux-hero-text"><div class="lux-kicker">{e(txt("tag"))}</div><h1>{e(txt("headline"))}<br><em>{e(txt("accent"))}</em></h1><p>{e(txt("intro"))}</p><div class="lux-hero-rule"></div><span class="lux-hero-credit">ARCHIQueens / ALMATY</span></div><div class="lux-criteria"><div class="lux-criteria-cap">01 — 04</div><h3>{e(txt("criteria"))}</h3><div class="lux-criteria-grid">{criteria}</div></div></section>',unsafe_allow_html=True)
    with st.container(horizontal=True,key='lux_actions'):
        st.button(txt('start'),key='lux_start',type='primary',icon=':material/arrow_forward:',on_click=set_page,args=('analysis',))
        st.button(txt('ask'),key='lux_ask',icon=':material/auto_awesome:',on_click=set_page,args=('architect',))
    section('01',txt('steps'),txt('step_intro'))
    cards=[]
    for n,(title,desc) in enumerate(STEPS,1):
        cards.append(f'<article class="lux-card lux-step"><div class="lux-cardtop"><span class="lux-num">0{n}</span>{svg(STEP_ICONS[n-1])}</div><h3>{e(title[i])}</h3><p>{e(desc[i])}</p></article>')
    st.markdown('<div class="lux-grid">'+''.join(cards)+'</div>',unsafe_allow_html=True)
    section('02',txt('features'),txt('feature_intro'))
    cards=[]
    for icon,title,desc in FEATURES:
        cards.append(f'<article class="lux-card lux-feature"><div class="lux-icon">{svg(ICONS[icon])}</div><div><h3>{e(title[i])}</h3><p>{e(desc[i])}</p></div></article>')
    st.markdown('<div class="lux-grid">'+''.join(cards)+'</div>',unsafe_allow_html=True)
    with st.container(horizontal=True,key='lux_tools'):
        st.button(txt('explore'),key='lux_visual',icon=':material/image:',on_click=set_page,args=('visualization',))
        st.button(txt('budget'),key='lux_report',icon=':material/calculate:',on_click=set_page,args=('report',))
    st.markdown(f'<div class="lux-note"><span>✦</span>{e(txt("note"))}</div>',unsafe_allow_html=True)

CSS = """<style>
:root{--lux-wine:#641D32;--lux-deep:#40101F;--lux-gold:#B98C65;--lux-paper:#F8F4EF;--lux-ink:#40101F;--lux-line:#E2D3C6;}
.stApp,[data-testid="stAppViewContainer"], [data-testid="stMain"]{background:#F8F4EF!important;color:var(--lux-ink);}
[data-testid="stHeader"]{background:#F8F4EF!important;}
.block-container, [data-testid="stMain"] .block-container{max-width:1320px!important;background:transparent!important;box-shadow:none!important;border:0!important;padding:2.8rem clamp(1rem,3.5vw,3.6rem) 2rem!important;}
.stMain h1,.stMain h2,.lux-section h2{font-family:Georgia,'Times New Roman',serif!important;font-weight:500!important;color:var(--lux-deep);letter-spacing:-.035em;}
.stMain h3{color:var(--lux-deep);letter-spacing:-.02em;}
.st-key-lux_header{background:linear-gradient(115deg,#40101F,#641D32)!important;padding:1.15rem 1.4rem .8rem!important;border:1px solid #7A4050!important;border-radius:15px!important;box-shadow:0 12px 30px #40101F16;}
.lux-brand{display:flex;align-items:center;gap:12px;color:#E1BC95;}
.lux-brand svg{width:42px;height:42px;flex-shrink:0;}
.lux-wordmark{font:500 1.65rem/1.15 Georgia,'Times New Roman',serif;color:#FFF8F0;}
.lux-brandline{font-size:.68rem;letter-spacing:.12em;color:#E1BC95;margin-top:.25rem;}
.st-key-lux_brandrow{padding-bottom:.7rem;border-bottom:1px solid #B98C654D;}
.st-key-lux_language button,.st-key-lux_nav button{box-shadow:none!important;transform:none!important;min-height:37px!important;padding:.4rem .65rem!important;}
.st-key-lux_language button{border-radius:7px!important;min-width:44px;}
.st-key-lux_language button[kind="secondary"]{background:transparent!important;border:1px solid #B98C6577!important;color:#FFF8F0!important;}
.st-key-lux_language button[kind="primary"]{background:#E3BC92!important;border:1px solid #E3BC92!important;color:#40101F!important;}
.st-key-lux_nav button{border-radius:7px!important;white-space:normal!important;font-size:.87rem!important;}
.st-key-lux_nav button[kind="secondary"]{background:transparent!important;border:1px solid transparent!important;color:#FFF8F0!important;}
.st-key-lux_nav button[kind="primary"]{background:#F0CFAD!important;color:#40101F!important;border:1px solid #F0CFAD!important;}
.st-key-lux_nav button p,.st-key-lux_language button p,.st-key-lux_nav button span,.st-key-lux_language button span{color:inherit!important;font-size:inherit!important;}
.st-key-lux_nav button:hover,.st-key-lux_language button:hover{border-color:#E3BC92!important;}
.lux-hero{display:grid;grid-template-columns:1.3fr .7fr;gap:2rem;align-items:end;min-height:390px;padding:clamp(1.5rem,4vw,3.5rem);background:radial-gradient(ellipse at 90% 0%,#8E4A56 0%,#641D32 45%,#40101F 85%);border-radius:16px;overflow:hidden;box-shadow:0 16px 35px #40101F18;}
.lux-kicker{color:#E5C6A3;font-size:.7rem;letter-spacing:.13em;font-weight:600;line-height:1.6;}
.lux-hero h1{color:#FFF9F2!important;font-family:Georgia,'Times New Roman',serif!important;font-size:clamp(2.5rem,5vw,4.7rem)!important;line-height:1.02!important;letter-spacing:-.045em;margin:1rem 0!important;padding:0!important;font-weight:400!important;overflow-wrap:anywhere;}
.lux-hero h1 em{color:#EDC9A4;font-weight:400;}
.lux-hero p{color:#FFF3E9!important;max-width:38rem;line-height:1.7;font-size:1rem;margin:0;}
.lux-hero-rule{width:62px;height:2px;background:#D0A576;margin:1.5rem 0 .65rem;}
.lux-hero-credit{font-size:.72rem;color:#E9CCAD;letter-spacing:.11em;}
.lux-criteria{background:#FFF8EF!important;border:1px solid #E8CFB7;padding:1.2rem;border-radius:12px;box-shadow:0 12px 40px #27091633;}
.lux-criteria-cap{color:#92623C;font-size:.72rem;font-weight:700;letter-spacing:.15em;}
.lux-criteria h3{font:500 1.35rem Georgia,serif!important;margin:.55rem 0 1rem;padding:0;}
.lux-criteria-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:.75rem;}
.lux-criterion{display:flex;flex-direction:column;gap:.45rem;padding:.65rem 0;border-top:1px solid #E2D3C6;color:#40101F;font-size:.82rem;overflow-wrap:anywhere;}
.lux-criterion svg{width:26px;height:26px;color:#94633D;}
.stButton button,.stDownloadButton button{border-radius:9px!important;min-height:44px;font-weight:600;white-space:normal;}
.stButton button[kind="primary"],.stDownloadButton button[kind="primary"]{background:#641D32;color:white;border-color:#641D32;}
.stButton button[kind="secondary"],.stDownloadButton button[kind="secondary"]{background:#FFFDF9;color:#641D32;border-color:#D5BBA2;}
.st-key-lux_actions button[kind="primary"]{background:#B98C65!important;color:#301019!important;border:1px solid #B98C65!important;}
.st-key-lux_actions button[kind="primary"] p,.st-key-lux_actions button[kind="primary"] span{color:#301019!important;}
.st-key-lux_actions button[kind="secondary"],.st-key-lux_tools button{background:#FFFDF9!important;color:#641D32!important;border:1px solid #B98C65!important;}
.st-key-lux_actions button[kind="secondary"] p,.st-key-lux_tools button p{color:#641D32!important;}
.lux-section{padding:1.25rem 0 .25rem;border-top:1px solid #E2D3C6;margin-top:1.2rem;}
.lux-index{color:#92623C;font-size:.7rem;letter-spacing:.14em;font-weight:700;}
.lux-section h2{font-size:clamp(1.65rem,3vw,2.5rem)!important;margin:.5rem 0!important;padding:0!important;}
.lux-section p{color:#66545B;margin:.25rem 0;line-height:1.6;}
.lux-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px;}
.lux-card,.tile{min-width:0;background:#FFFDF9!important;border:1px solid #E2D3C6!important;border-radius:12px!important;padding:1.15rem!important;box-shadow:0 4px 12px #40101F07;overflow-wrap:anywhere;}
.lux-cardtop{display:flex;justify-content:space-between;align-items:center;gap:12px;}
.lux-num{font:500 1.75rem Georgia,serif;color:#92623C;}
.lux-cardtop svg,.lux-icon svg{width:32px;height:32px;color:#641D32;}
.lux-card h3{font-size:1.05rem!important;line-height:1.35;margin:.7rem 0 .45rem!important;padding:0!important;color:#40101F!important;}
.lux-card p,.tile p{color:#66545B!important;font-size:.91rem;line-height:1.6;margin:0;}
.lux-feature{display:flex;align-items:flex-start;gap:1rem;}
.lux-feature h3{margin-top:0!important;}
.lux-icon{flex:0 0 44px;width:44px;height:44px;background:#F3E8DC;border-radius:8px;display:grid;place-items:center;}
.lux-icon svg{width:25px;height:25px;}
.lux-note{display:flex;gap:.75rem;align-items:center;border-left:3px solid #B98C65;background:#F0E5D9;color:#59434A;padding:1rem;border-radius:0 8px 8px 0;font-size:.86rem;line-height:1.5;}
.lux-note span{color:#92623C;font-size:1.2rem;}
[data-testid="stFileUploaderDropzone"]{background:#FFFDF9!important;border:1px dashed #B98C65!important;border-radius:12px!important;}
[data-baseweb="input"],[data-baseweb="textarea"],[data-baseweb="select"]>div{background:#FFFDF9;border-radius:9px;}
[data-testid="stMetric"]{background:#FFFDF9;border:1px solid #E2D3C6;border-radius:12px;padding:.85rem;}
[data-testid="stExpander"]{background:#FFFDF9;border:1px solid #E2D3C6;border-radius:10px;}
[data-testid="stImage"] img{border-radius:12px;}
.st-key-urban_chat_panel,.st-key-urban_chat_log{background:#F2E9DF!important;}
.st-key-v5_examples button{background:#FFFDF9!important;border:1px solid #D5BBA2!important;}
.footer{background:#40101F!important;color:#F0CFAD!important;border:0!important;border-top:2px solid #B98C65!important;border-radius:12px;padding:1.4rem!important;margin:1.5rem 0 0!important;font-size:.8rem;letter-spacing:.04em;}
@media(max-width:900px){.lux-grid{grid-template-columns:repeat(2,minmax(0,1fr));}.lux-hero{grid-template-columns:1fr;gap:1.2rem;min-height:0;}.lux-criteria-grid{grid-template-columns:repeat(4,minmax(0,1fr));}.st-key-lux_header{padding:.9rem!important;}}
@media(max-width:560px){.block-container,[data-testid="stMain"] .block-container{padding:2rem .85rem!important;}.lux-grid{grid-template-columns:1fr;}.lux-criteria-grid{grid-template-columns:repeat(2,minmax(0,1fr));}.lux-hero{padding:1.25rem;}.lux-hero h1{font-size:2.65rem!important;}.lux-wordmark{font-size:1.35rem;}.lux-brandline{font-size:.6rem;}.lux-brand svg{width:34px;height:34px;}.st-key-lux_nav button{font-size:.78rem!important;padding:.32rem .45rem!important;min-height:40px!important;}.lux-feature{gap:.8rem;}}
@media(prefers-reduced-motion:reduce){.stButton button,.tile{transition:none!important;transform:none!important;}}
</style>"""

RESPONSIVE = """<style>
.block-container,[data-testid="stMain"] .block-container{max-width:none!important;width:100%!important;padding:2.7rem clamp(.8rem,2vw,2.2rem) 2rem!important;}
.lux-mobile-hint{display:none;color:#F0CFAD;font-size:.85rem;}
.st-key-lux_nav button[kind="primary"] p,.st-key-lux_language button[kind="primary"] p{color:#40101F!important;}
@media(min-width:1001px){[data-testid="stSidebar"],[data-testid="stSidebarCollapsedControl"],[data-testid="collapsedControl"]{display:none!important;}}
@media(max-width:1000px){.st-key-lux_nav{display:none!important;}.lux-mobile-hint{display:block;}[data-testid="stToolbar"],[data-testid="stSidebarCollapsedControl"],[data-testid="collapsedControl"],[data-testid="stSidebarCollapseButton"]{visibility:visible!important;}[data-testid="stSidebarCollapsedControl"],[data-testid="collapsedControl"]{display:flex!important;opacity:1!important;}[data-testid="stSidebar"]{background:#40101F!important;}.st-key-lux_mobile button{background:#552033!important;color:#FFF8F0!important;border:1px solid #815061!important;text-align:left!important;}.st-key-lux_mobile button p,.st-key-lux_mobile button span,.st-key-lux_mobile [data-testid="stCaptionContainer"] p{color:#FFF8F0!important;}.st-key-lux_mobile button[kind="primary"]{background:#E3BC92!important;color:#40101F!important;}.st-key-lux_mobile button[kind="primary"] p,.st-key-lux_mobile button[kind="primary"] span{color:#40101F!important;}.block-container,[data-testid="stMain"] .block-container{padding:3rem .8rem 1.5rem!important;}}
</style>"""
DARK = """<style>
:root{--lux-paper:#20181C;--lux-ink:#F6EBE2;--lux-line:#614954;--lux-deep:#F5E4D4;--sand:#20181C;--deep:#F5E4D4;--wine:#E3B58F;}
.stApp,[data-testid="stAppViewContainer"],[data-testid="stMain"],[data-testid="stHeader"]{background:#20181C!important;color:#F6EBE2!important;}
.stMain h1,.stMain h2,.stMain h3,.stMain [data-testid="stMarkdownContainer"] p,.stMain [data-testid="stWidgetLabel"] p,.stMain [data-testid="stCaptionContainer"] p,.stMain [data-testid="stText"],.stMain [data-testid="stMetricValue"],.stMain [data-testid="stMetricLabel"]{color:#F6EBE2!important;}
.lux-card,.tile,.lux-criteria,[data-testid="stMetric"],[data-testid="stExpander"],[data-testid="stFileUploaderDropzone"],.placeholder{background:#30232A!important;color:#F6EBE2!important;border-color:#614954!important;}
.lux-card h3,.lux-card p,.tile p,.lux-criterion,.lux-section p,.lux-note,.lux-criteria h3{color:#F6EBE2!important;}.lux-note,.lux-icon{background:#392B32!important;}.lux-cardtop svg,.lux-icon svg,.lux-criterion svg,.lux-num,.lux-index{color:#E3B58F!important;}
[data-baseweb="input"],[data-baseweb="textarea"],[data-baseweb="select"]>div,[data-baseweb="popover"],[role="listbox"],[role="option"]{background:#30232A!important;color:#F6EBE2!important;}input,textarea,[data-baseweb="select"] *{color:#F6EBE2!important;}input::placeholder,textarea::placeholder{color:#C8B5BC!important;}
.stMain button[kind="secondary"],.stMain button[kind="secondaryFormSubmit"]{background:#392B32!important;color:#F6EBE2!important;border-color:#815061!important;}.stMain button[kind="secondary"] p,.stMain button[kind="secondaryFormSubmit"] p{color:inherit!important;}.st-key-lux_nav button[kind="secondary"],.st-key-lux_language button[kind="secondary"]{background:transparent!important;}
.st-key-urban_chat_panel,.st-key-urban_chat_log{background:#30232A!important;}.st-key-urban_chat_log [data-testid="stChatMessage"]{background:#392B32!important;color:#F6EBE2!important;}.st-key-v5_examples button{background:#392B32!important;}
[data-testid="stFileUploaderDropzoneInstructions"] > div::before{color:#F6EBE2!important;}.stMain [data-testid="stAlert"] p{color:#40101F!important;} .st-key-lux_nav button[kind="primary"] p,.st-key-lux_language button[kind="primary"] p{color:#40101F!important;} .lux-hero p{color:#FFF3E9!important;}
</style>"""
