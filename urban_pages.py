"""Separate pages, authenticated API access and server-side quota reservation."""
from urllib.parse import urlparse
import logging
import requests
import streamlit as st
import portal

TEXT = {
    'visualization': ('ЖИ визуализациясы', 'ИИ-визуализация', 'AI Visualization'),
    'report': ('Бюджет және есеп', 'Бюджет и отчёт', 'Budget & Report'),
    'login': ('ЖИ функцияларын пайдалану үшін Google аккаунтыңызға кіріңіз.', 'Для работы с ИИ войдите через Google.', 'Sign in with Google to use AI features.'),
    'login_button': ('Google арқылы кіру', 'Войти через Google', 'Sign in with Google'),
    'login_error': ('Google арқылы кіру баптауларын тексеріңіз.', 'Проверьте настройки входа через Google.', 'Check Google sign-in configuration.'),
    'need_result': ('Алдымен «Аумақты талдау» бөлімінде осы тілде фотосуретті талдаңыз.', 'Сначала проанализируйте фото на этом языке в разделе анализа территории.', 'First analyze the photo in this language on the site analysis page.'),
    'go_analysis': ('Аумақты талдауға өту', 'Перейти к анализу территории', 'Go to site analysis'),
    'limit': ('Бүгінгі ЖИ сұраныстарының лимиті аяқталды. Ертең қайталап көріңіз.', 'Дневной лимит ИИ-запросов исчерпан. Попробуйте завтра.', 'Daily AI request limit reached. Try again tomorrow.'),
    'quota_error': ('Сұраныс лимитін тексеру мүмкін болмады. Supabase баптауларын және SQL кодын тексеріңіз.', 'Не удалось проверить лимит. Проверьте Supabase и SQL-код.', 'Could not verify request limits. Check Supabase and the SQL migration.'),
    'budget_intro': ('Жұмыс көлемін және бірлік бағасын енгізіп, болжамды бюджетті есептеңіз.', 'Введите объёмы и цены за единицу для предварительного расчёта.', 'Enter quantities and unit prices to estimate the budget.'),
    'pdf_title': ('Талдаудың PDF есебі', 'PDF-отчёт анализа', 'Analysis PDF report'),
    'session_note': ('Талдау мен бастапқы фото осы браузер сессиясында қолжетімді.', 'Анализ и исходное фото доступны в текущей сессии браузера.', 'The assessment and original photo are available in the current browser session.'),
}

def t(key):
    return TEXT[key][{'KZ':0,'RU':1,'EN':2}.get(st.session_state.get('lang'),0)]

def require_account(widget_key):
    if portal.owner():
        return True
    st.info(t('login'))
    if st.button(t('login_button'), key='v5_login_'+widget_key, icon=':material/login:', type='primary', use_container_width=True):
        if portal.secret('auth'):
            st.login()
        else:
            st.warning(t('login_error'))
    return False

def reserve_request(feature):
    """Fail closed; charge a slot before an external request, even if it fails."""
    uid=portal.owner()
    if not uid:
        st.warning(t('login')); return False
    if feature not in ('analysis','chat','image'):
        raise ValueError('Unknown quota feature')
    try:
        url=str(portal.secret('SUPABASE_URL')).strip().rstrip('/')
        if url.endswith('/rest/v1'): url=url[:-len('/rest/v1')]
        u=urlparse(url)
        key=str(portal.secret('SUPABASE_SECRET_KEY')).strip()
        if (u.scheme!='https' or not u.hostname or not u.hostname.endswith('.supabase.co') or u.username or u.password or u.port or u.path or u.query or u.fragment or not key or key.startswith('sb_publishable_')):
            raise ValueError('Invalid server config')
        headers={'apikey':key,'Content-Type':'application/json'}
        if not key.startswith('sb_secret_'): headers['Authorization']='Bearer '+key
        r=requests.post(url+'/rest/v1/rpc/urban_reserve_ai_v5',headers=headers,json={'p_owner':uid,'p_feature':feature},timeout=12,allow_redirects=False)
        if not 200<=r.status_code<300:
            logging.getLogger('urbanscan.quota').error('URBAN_QUOTA HTTP %s',r.status_code)
            raise ValueError('Quota RPC failed')
        allowed=r.json()
        if allowed is True: return True
        if allowed is False:
            st.warning(t('limit')); return False
        raise ValueError('Invalid quota reply')
    except (requests.RequestException, ValueError):
        st.error(t('quota_error')); return False

def current_result(current_input):
    if current_input is None or st.session_state.get('ai_input')!=current_input:
        return None
    if st.session_state.get('ai_owner')!=portal.owner(): return None
    result=st.session_state.get('ai_results',{}).get(st.session_state.get('lang','KZ'))
    return result if result and result.get('is_urban') else None

def go_analysis(set_page, key):
    st.info(t('need_result'))
    st.button(t('go_analysis'), key=key, on_click=set_page,args=('analysis',),use_container_width=True)

def render_visualization_page(current_input,set_page):
    st.title(t('visualization'))
    if not require_account('visualization'): return
    result=current_result(current_input)
    if not result:
        go_analysis(set_page,'v5_visual_go'); return
    st.caption(t('session_note'))
    from image_generator import render_visualization
    render_visualization(result,st.session_state.get('preview_bytes'),st.session_state.get('lang','KZ'))

def render_report_page(tr,current_input,set_page):
    st.title(t('report'))
    st.write(t('budget_intro'))
    from urban_tools import render_budget
    lang=st.session_state.get('lang','KZ')
    render_budget(lang,'standalone_budget')
    st.divider()
    st.subheader(t('pdf_title'))
    if not require_account('pdf'): return
    result=current_result(current_input)
    if not result:
        go_analysis(set_page,'v5_report_go'); return
    from pdf_report import render_pdf_download
    render_pdf_download(result,st.session_state.get('preview_bytes'),st.session_state.get('address_value',''),lang,tr)
