"""Architectural Editorial interface for UrbanScan AI; preserves navigation and data functions."""
from pathlib import Path
from html import escape
import base64
import streamlit as st
from home_features import STEPS, FEATURES, ICONS
import workspace
import portal

PAGES = ('home','analysis','visualization','report','account','about','team','architect','materials','gallery')
LABELS = {
 'materials': ('Материалдар','Материалы','Materials'), 'gallery': ('Галерея','Галерея','Gallery'),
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
NAV_ICONS = dict(zip(PAGES,('home','center_focus_strong','image','calculate','account_circle','info','group','auto_awesome','inventory_2','collections')))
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
    return LABELS[key][idx()]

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

    workspace.get_theme()
    st.session_state.setdefault('navy_mode','dark')
    mode=st.session_state.navy_mode
    st.markdown(CSS+(LIGHT if mode=='light' else ''),unsafe_allow_html=True)

def asset(name):
    p=Path(__file__).with_name('navy_'+name+'.webp')
    if not p.exists():p=p.parent/'assets'/'background.jpg'
    if not p.exists():return ''
    return 'data:image/'+('webp' if p.suffix=='.webp' else 'jpeg')+';base64,'+base64.b64encode(p.read_bytes()).decode()
    
def navigate(page, set_page):
    st.session_state.future_drawer=False
    set_page(page)

def toggle_drawer():
    st.session_state.future_drawer=not st.session_state.get('future_drawer',False)

def render_header(tr,set_page,languages):
    inject_styles()
    order=('home','analysis','visualization','report','materials','gallery','about','team','account','architect')
    with st.container(key='lux_header'):
        with st.container(horizontal=True,horizontal_alignment='distribute',vertical_alignment='center',key='lux_brandrow'):
            st.markdown('<div class="lux-brand">'+LOGO+'<div><div class="lux-wordmark">UrbanScan AI</div><div class="lux-brandline">ARCHIQueens · АЖиОЗ-25-4</div></div></div>',unsafe_allow_html=True)
            with st.container(horizontal=True,width='content',gap=None,key='lux_language'):
                for lang in languages:
                    st.button(lang,key='future_lang_'+lang,type='primary' if st.session_state.get('lang','KZ')==lang else 'secondary',on_click=set_language,args=(lang,))
                st.button('☀' if st.session_state.navy_mode=='dark' else '☾',key='future_theme',help=workspace.L('Түс режимі','Цветовой режим','Color mode'),on_click=toggle_navy)
            with st.container(key='future_mobile_toggle'):
                st.button(workspace.L('Мәзір','Меню','Menu'),icon=':material/menu:',key='future_menu',on_click=toggle_drawer)
        with st.container(horizontal=True,gap=None,key='lux_nav'):
            for page in order:
                st.button(txt(page),icon=':material/'+NAV_ICONS[page]+':',key='future_nav_'+page,type='primary' if st.session_state.get('page','home')==page else 'secondary',on_click=navigate,args=(page,set_page))
    if st.session_state.get('future_drawer',False):
        with st.container(key='future_drawer'):
            st.button(workspace.L('Жабу','Закрыть','Close'),icon=':material/close:',key='future_close',on_click=toggle_drawer)
            for page in order:
                st.button(txt(page),icon=':material/'+NAV_ICONS[page]+':',key='future_mobile_'+page,type='primary' if st.session_state.get('page','home')==page else 'secondary',on_click=navigate,args=(page,set_page),use_container_width=True)

def section(n,title,subtitle):
    st.markdown(f'<div class="lux-section"><h2>{e(title)}</h2><p>{e(subtitle)}</p></div>',unsafe_allow_html=True)


def render_home(tr,set_page):
    i=idx()
    st.markdown(f'<section class="nh" style="background-image:linear-gradient(180deg,#04172b88,transparent 42%,#041426ed),url({asset("city")})"><h1>URBANSCAN AI</h1><div><strong>{e(txt("headline"))} {e(txt("accent"))}</strong><p>{e(txt("intro"))}</p></div></section>',unsafe_allow_html=True)
    with st.container(horizontal=True,key='lux_actions'):
        st.button(txt('start'),key='lux_start',type='primary',icon=':material/arrow_forward:',on_click=set_page,args=('analysis',))
        st.button(txt('ask'),key='lux_ask',icon=':material/auto_awesome:',on_click=set_page,args=('architect',))
    criteria=''.join(f'<div><img alt="" src="{asset(str(n))}"><span>{svg(path)}{e(tr(key))}</span></div>' for n,(key,path) in enumerate(CRITERIA_ICONS.items()))
    st.markdown(f'<h2 class="nhead">{e(txt("criteria"))}</h2><div class="ncriteria">{criteria}</div>',unsafe_allow_html=True)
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

def render_materials():
    # Keep the complete catalogue in its own page, not on the home page.
    from materials_library import render_materials as catalogue
    catalogue()



CSS="""<style>
:root,.stApp{--f-bg:#081626;--f-card:#102339;--f-text:#f5f9ff;--f-muted:#bdccda;--f-border:#30465d;--f-primary:#87bfe2;--f-line:var(--f-border);--lux-wine:var(--f-primary);--lux-ink:var(--f-text);--lux-paper:var(--f-bg);--lux-line:var(--f-border)}
.stApp,[data-testid=stAppViewContainer],[data-testid=stHeader]{background:var(--f-bg)!important;color:var(--f-text)!important}
.stApp .block-container{max-width:none!important;padding:3.6rem 3.4vw 3rem!important;width:100%}
.stApp :is(h1,h2,h3,h4,p,label,small,li){font-family:Arial,sans-serif!important;color:inherit!important}
.stApp :is(h1,h2,h3){letter-spacing:-.035em;line-height:1.1}
.stApp h2{font-size:clamp(23px,3vw,50px);font-weight:500;text-transform:uppercase}
.stApp h3{font-size:21px}
.stApp button[kind]{border-radius:7px!important;background:var(--f-card)!important;color:var(--f-text)!important;border:1px solid var(--f-border)!important;transition:background .2s,transform .2s}
.stApp button[kind]:hover{transform:translateY(-2px);border-color:var(--f-primary)!important}
.stApp button[kind=primary],.stApp button[kind=primaryFormSubmit]{background:#cee7fd!important;color:#09182b!important}
.stApp [data-baseweb=input],.stApp [data-baseweb=textarea],.stApp [data-baseweb=select]>div{background:var(--f-card)!important;color:var(--f-text)!important;border-color:var(--f-border)}
.stApp :is(input,textarea){color:var(--f-text)!important;-webkit-text-fill-color:var(--f-text)!important}
.stApp [data-testid=stCaptionContainer]{color:var(--f-muted)!important}
.lux-brand,.ncriteria span,.lux-cardtop,.lux-feature,.lux-note{display:flex;gap:14px;align-items:center}
.lux-wordmark{font:bold 22px Arial;letter-spacing:-1px}.lux-brandline{font:10px Arial;letter-spacing:.13em}
.lux-brand svg{width:35px;height:40px}
.st-key-lux_header{border-bottom:1px solid var(--f-border);padding-bottom:10px}
.st-key-lux_header button[kind]{border:0!important;background:transparent!important;padding:7px 10px!important}
.st-key-lux_header button[kind=primary]{background:var(--f-card)!important;color:var(--f-primary)!important}
.st-key-lux_header button p{font-size:13px!important}
.st-key-lux_nav{gap:4px!important;justify-content:space-between}
.st-key-future_mobile_toggle{display:none!important}
.nh{border-radius:10px;padding:3vw;min-height:clamp(410px,43vw,850px);background-size:cover;background-position:center;display:flex;flex-direction:column;justify-content:space-between;color:white!important;background-color:#142a40}
.stApp .nh h1{font:bold 11.45vw/.95 Arial,sans-serif!important;letter-spacing:-.075em!important;color:white!important;text-align:center;padding:0!important;white-space:nowrap;transform:scaleX(1.04)}
.nh strong{font:500 clamp(24px,2.8vw,52px) Arial;letter-spacing:-.03em}
.nh p{max-width:540px;margin:10px 0 0;line-height:1.45}
.ncriteria,.lux-grid{display:grid;grid-template-columns:repeat(4,1fr);gap:1.5vw}
.ncriteria img{display:block;width:100%;aspect-ratio:1.12;object-fit:cover;border-radius:6px}
.ncriteria span{padding:16px 0;font-size:clamp(15px,1.45vw,26px)}
.ncriteria svg,.lux-card svg{width:26px;height:26px;flex:none;color:var(--f-primary)}
.lux-grid{grid-template-columns:repeat(3,1fr)}
.lux-card{border-top:1px solid var(--f-border);padding:18px 0}
.lux-cardtop{justify-content:space-between;font-size:30px}
.lux-feature{align-items:flex-start}.lux-feature h3{padding-top:0}
.lux-card p,.lux-section p,.lux-note{color:var(--f-muted)!important}
.lux-section,.nhead{margin-top:32px}
@media(max-width:1120px){
.st-key-future_mobile_toggle{display:block!important;width:auto!important}.st-key-lux_nav{display:none!important}
.st-key-future_drawer{position:fixed!important;right:0;top:3.6rem;width:min(85vw,330px)!important;height:calc(100dvh - 3.6rem);overflow:auto;padding:16px;background:var(--f-bg);box-shadow:-20px 0 55px #0006;z-index:999}
}
@media(max-width:740px){
.nh{min-height:440px;padding:24px 15px;background-position:58% center}
.stApp .nh h1{font-size:11vw!important}
.ncriteria{grid-template-columns:1fr 1fr;gap:12px}.ncriteria span{gap:6px;font-size:14px}
.lux-grid{grid-template-columns:1fr}.lux-brandline{font-size:9px}.lux-wordmark{font-size:18px}
.stApp .block-container{padding:3.6rem 4vw 2rem!important}
}
</style>"""
LIGHT="""<style>.stApp{--f-bg:#edf3f8;--f-text:#0b2036;--f-card:#fff;--f-primary:#20537c;--f-border:#cad8e5;--f-muted:#43596e}</style>"""

def toggle_navy():
    st.session_state.navy_mode='light' if st.session_state.navy_mode=='dark' else 'dark'
