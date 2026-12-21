"""Account, persistent opt-in text history, support and expanded project page."""
import hashlib
import logging
import re
import time
import uuid
from urllib.parse import urlparse
import requests
import streamlit as st

TEXT = {
    'history': ('Талдау тарихы', 'История запросов', 'Analysis history'),
    'account': ('Жеке кабинет', 'Личный кабинет', 'My account'),
    'support': ('Қолдау қызметі', 'Служба поддержки', 'Support'),
    'learn': ('Жоба туралы', 'О проекте', 'About the project'),
    'edition': ('01 / ҚАЛАЛЫҚ ОРТАНЫ ТАЛДАУ', '01 / АНАЛИЗ ГОРОДСКОЙ СРЕДЫ', '01 / URBAN ENVIRONMENT ANALYSIS'),
    'stage_note': ('Фотосурет негізіндегі алдын ала ЖИ бағасы. Кәсіби сараптаманы алмастырмайды.', 'Предварительная ИИ-оценка по фотографии. Не заменяет профессиональную экспертизу.', 'Preliminary AI assessment from a photo. Not a substitute for professional assessment.'),
    'welcome': ('Қош келдіңіз!', 'Добро пожаловать!', 'Welcome!'),
    'guest': ('Қонақ режимі', 'Гостевой режим', 'Guest mode'),
    'guest_desc': ('Қонақ ретінде талдау мен PDF жүктеу қолжетімді. Тарих сақталмайды. Талдауға кіру коды қажет.', 'Гость может анализировать и скачивать PDF. История не сохраняется. Для анализа нужен код доступа.', 'Guests can analyze and download PDFs. History is not saved. Analysis requires the access code.'),
    'login': ('Google арқылы кіру', 'Войти через Google', 'Sign in with Google'),
    'continue': ('Қонақ ретінде жалғастыру', 'Продолжить как гость', 'Continue as guest'),
    'logout': ('Аккаунттан шығу', 'Выйти из аккаунта', 'Sign out'),
    'login_needed': ('Тарихты сақтау және көру үшін Google арқылы кіріңіз.', 'Войдите через Google для сохранения и просмотра истории.', 'Sign in with Google to save and view history.'),
    'not_ready': ('Бұл қызмет әлі бапталмаған. Әзірлеушіге хабарласыңыз.', 'Сервис ещё не настроен. Обратитесь к разработчику.', 'This service is not configured. Contact the developer.'),
    'db_error': ('Деректерді сақтау немесе алу мүмкін болмады. Кейін қайталап көріңіз.', 'Не удалось сохранить или получить данные. Повторите позже.', 'Could not save or retrieve data. Try again later.'),
    'save': ('Осы нәтижені тарихқа сақтау', 'Сохранить этот результат в истории', 'Save this result to history'),
    'save_note': ('Тек мәтіндік талдау, бағалар, тіл және уақыт сақталады. Фото мен мекенжай жеке өріс ретінде сақталмайды; ЖИ мәтінінде олар кездесу мүмкін.', 'Сохраняются текст анализа, оценки, язык и время. Фото и адрес отдельными полями не сохраняются; они могут встречаться в тексте ИИ.', 'Only result text, scores, language and time are stored. Photo and address are not stored as separate fields; they may appear in AI text.'),
    'saved': ('Талдау тарихқа сақталды.', 'Анализ сохранён в истории.', 'Analysis saved to history.'),
    'empty': ('Әзірге сақталған талдаулар жоқ.', 'Пока нет сохранённых анализов.', 'No saved analyses yet.'),
    'delete': ('Осы жазбаны өшіру', 'Удалить эту запись', 'Delete this record'),
    'delete_confirm': ('Өшіруді растау', 'Подтвердить удаление', 'Confirm deletion'),
    'deleted': ('Жазба өшірілді.', 'Запись удалена.', 'Record deleted.'),
    'support_intro': ('Қате, ұсыныс немесе сұрағыңыз болса, командаға хабарлама жіберіңіз.', 'Отправьте команде сообщение об ошибке, предложение или вопрос.', 'Send the team a bug report, suggestion or question.'),
    'contact': ('Жауап алуға арналған email (міндетті емес)', 'Email для ответа (необязательно)', 'Reply email (optional)'),
    'message': ('Хабарлама', 'Сообщение', 'Message'),
    'send': ('Хабарлама жіберу', 'Отправить сообщение', 'Send message'),
    'support_privacy': ('Хабарлама мен байланыс дерегі командаға көрінеді және деректер қорында сақталады. Құпия сөздер мен API кілттерін жазбаңыз.', 'Сообщение и контакт видны команде и сохраняются в базе. Не указывайте пароли и API-ключи.', 'The team can see your message and contact, which are stored in the database. Do not include passwords or API keys.'),
    'consent': ('Хабарламамды командаға жіберуге келісемін.', 'Согласен отправить сообщение команде.', 'I agree to send my message to the team.'),
    'sent': ('Хабарлама қабылданды. Команда оны деректер қорынан қарайды.', 'Сообщение принято. Команда увидит его в базе данных.', 'Message received. The team can review it in the database.'),
    'invalid': ('Хабарлама кемінде 10 таңбадан тұруы және келісім белгіленуі керек.', 'Введите минимум 10 символов и подтвердите согласие.', 'Enter at least 10 characters and confirm consent.'),
    'wait': ('Келесі хабарламаны бір минуттан кейін жіберіңіз.', 'Следующее сообщение можно отправить через минуту.', 'Please wait a minute before sending another message.'),
    'faq': ('Жиі қойылатын сұрақтар', 'Частые вопросы', 'Frequently asked questions'),
    'q1': ('Неліктен жалпы баға шықпайды?', 'Почему нет общей оценки?', 'Why is there no overall score?'),
    'a1': ('Төрт критерийдің біріне дерек жеткіліксіз болса, жалпы балл есептелмейді.', 'Общий балл не рассчитывается, если по одному из критериев недостаточно данных.', 'The overall score is withheld if any criterion lacks sufficient evidence.'),
    'q2': ('PDF қалай жүктеледі?', 'Как скачать PDF?', 'How do I download the PDF?'),
    'a2': ('Сәтті талдаудан кейін PDF батырмасын басыңыз.', 'После успешного анализа нажмите кнопку PDF.', 'Click PDF after a successful analysis.'),
    'q3': ('Неліктен кіру коды қажет?', 'Зачем нужен код доступа?', 'Why is an access code required?'),
    'a3': ('ЖИ сұраныстары ақылы. Код жобаның API балансын қорғайды.', 'ИИ-запросы платные. Код защищает баланс API проекта.', 'AI calls cost money. The code protects the project API balance.'),
    'mission_title': ('Миссиямыз', 'Наша миссия', 'Our mission'),
    'mission': ('Біздің миссиямыз — қалалық ортаны зерттеуді қарапайым әрі қолжетімді ету. Біз адамға бағытталған, қауіпсіз және жайлы қоғамдық кеңістіктерді қалыптастыруға көмектесетін цифрлық құрал ұсынамыз. Жоба сәулеттік шешімдерді әзірлеудің бастапқы кезеңінде нақты мәселелерге назар аударуға мүмкіндік береді.', 'Наша миссия — сделать исследование городской среды простым и доступным. Мы предлагаем цифровой инструмент, помогающий формировать безопасные, комфортные и ориентированные на человека общественные пространства. Проект позволяет сосредоточиться на конкретных проблемах на начальном этапе разработки архитектурных решений.', 'Our mission is to make urban environment assessment simple and accessible. We offer a digital tool that helps shape safe, comfortable and human-centered public spaces. The project supports attention to specific issues during the early stages of architectural design.'),
    'process_title': ('UrbanScan AI қалай жұмыс істейді?', 'Как работает UrbanScan AI?', 'How does UrbanScan AI work?'),
    'process': ('Пайдаланушы зерттелетін аумақтың фотосуретін жүктеп, қажет болса мекенжайын көрсетеді. Жасанды интеллект суреттегі көрінетін белгілерді көгалдандыру, қолжетімділік, жайлылық және қауіпсіздік критерийлері бойынша талдайды. Жүйе анықталған мәселелерді, алдын ала бағаларды және абаттандыру бойынша ұсыныстарды түсінікті форматта көрсетеді. Пайдаланушы нәтижелерді диаграмма арқылы қарап, PDF есепті жүктей алады немесе ұсыныстар негізінде аумақтың жаңа концептуалдық көрінісін жасай алады.', 'Пользователь загружает фотографию территории и при необходимости указывает адрес. Искусственный интеллект анализирует видимые признаки по критериям озеленения, доступности, комфорта и безопасности. Система представляет выявленные проблемы, предварительные оценки и рекомендации по благоустройству в понятном формате. Пользователь может изучить результаты на диаграмме, скачать PDF-отчёт или создать концептуальный образ территории на основе рекомендаций.', 'Users upload a photograph of the site and optionally enter its address. AI analyzes visible features according to greenery, accessibility, comfort and safety. The system presents identified issues, preliminary scores and improvement recommendations in a clear format. Users can review the results in a chart, download a PDF report or generate a conceptual visualization based on the recommendations.'),
    'research_more': ('Біздің зерттеуімізге 32 респондент қатысып, 10 сұраққа жауап берді. Қатысушылардың 53,1%-ы қолжетімділік мәселесін, 40,6%-ы жарықтандыру мен орындықтардың жетіспеуін атап өтті. Сауалнама нәтижелері жобаның негізгі бағалау бағыттарын негіздеуге көмектесті.', 'В нашем исследовании 32 респондента ответили на 10 вопросов. 53,1% участников отметили проблемы доступности, 40,6% — недостаток освещения и скамеек. Результаты опроса помогли обосновать основные направления оценки проекта.', 'Our survey involved 32 respondents and 10 questions. Of the participants, 53.1% reported accessibility problems and 40.6% reported insufficient lighting and seating. The survey findings helped inform the project’s main assessment criteria.'),
    'difference_title': ('Біздің ерекшелігіміз', 'Наше отличие', 'What makes us different'),
    'difference': ('UrbanScan AI аумақты фотосурет арқылы алдын ала талдауды және архитектуралық шешімдерді визуализациялауды бір платформада біріктіреді. Before / After функциясы ұсынылған өзгерістерді бастапқы көрініспен салыстыруға мүмкіндік береді. Бюджет калькуляторы пайдаланушы енгізген көлемдер мен бағалар негізінде болжамды шығынды есептеуге көмектеседі, ал AI Architect сәулет пен урбанистика бойынша қосымша кеңес береді. Үш тілдегі түсінікті интерфейс пен PDF есеп нәтижелерді оқу жобаларында және абаттандыру идеяларын талқылауда қолдануға ыңғайлы етеді.', 'UrbanScan AI объединяет предварительный анализ территории по фотографии и визуализацию архитектурных решений в одной платформе. Функция Before / After позволяет сравнить предложенные изменения с исходным состоянием. Калькулятор бюджета помогает оценить затраты по введённым пользователем объёмам и ценам, а AI Architect предоставляет дополнительные консультации по архитектуре и урбанистике. Понятный трёхъязычный интерфейс и PDF-отчёт упрощают использование результатов в учебных проектах и обсуждении идей благоустройства.', 'UrbanScan AI combines preliminary photo-based site analysis and architectural visualization in one platform. Before / After comparison allows users to compare proposed changes with the original scene. The budget calculator estimates costs from user-entered quantities and prices, while AI Architect provides additional guidance on architecture and urban planning. A clear trilingual interface and PDF reporting make the results convenient for academic projects and discussions of improvement ideas.'),
    'about_intro': ('UrbanScan AI — жасанды интеллект негізінде қалалық ортаны зерттеуге, бағалауға және жақсартуға арналған цифрлық архитектуралық платформа. Жобаны ARCHIQueens командасы әзірледі. Оның негізгі мақсаты — Алматы қаласындағы аулалар, көшелер мен қоғамдық кеңістіктерді тұрғындарға ыңғайлы, қауіпсіз және қолжетімді етуге көмектесу. Платформа фотосурет арқылы аумақтың қазіргі жағдайын алдын ала бағалап, негізгі мәселелерін анықтайды. Талдау нәтижесінде пайдаланушы абаттандыру бойынша ұсыныстар мен архитектуралық визуализация жасау мүмкіндігін алады. UrbanScan AI сәулет, урбанистика және заманауи цифрлық технологияларды бір ортаға біріктіреді.', 'UrbanScan AI — цифровая архитектурная платформа на основе искусственного интеллекта для исследования, оценки и улучшения городской среды. Проект разработан командой ARCHIQueens. Его главная цель — помочь сделать дворы, улицы и общественные пространства Алматы удобнее, безопаснее и доступнее для жителей. Платформа предварительно оценивает состояние территории по фотографии и выявляет основные проблемы. По итогам анализа пользователь получает рекомендации по благоустройству и возможность создать архитектурную визуализацию. UrbanScan AI объединяет архитектуру, урбанистику и современные цифровые технологии в одной среде.', 'UrbanScan AI is an AI-powered digital architecture platform for studying, assessing and improving urban environments. The project was developed by the ARCHIQueens team. Its main goal is to help make Almaty’s courtyards, streets and public spaces more comfortable, safe and accessible for residents. The platform provides a preliminary assessment of a site from a photograph and identifies key issues. After the analysis, users receive improvement recommendations and can create an architectural visualization. UrbanScan AI brings architecture, urban planning and modern digital technologies together in one platform.'),
    'problem': ('Алматы қаласындағы кейбір аулалар мен қоғамдық кеңістіктердің абаттандыру деңгейі жеткіліксіз. Жаяу жүргіншілер жолдарының сапасыздығы, жасыл желектердің аздығы және демалыс орындарының жетіспеуі тұрғындардың күнделікті өміріне әсер етеді. Кедергісіз қозғалысқа жағдай жасалмауы егде жастағы адамдарға, балаларға және қозғалысы шектеулі азаматтарға қиындық тудыруы мүмкін. Аумақтың мәселелерін анықтау мен оны жақсарту жолдарын іздеу арнайы білім мен уақытты талап етеді. UrbanScan AI осы үдерісті жеңілдетіп, қалалық кеңістіктің көрінетін кемшіліктерін жүйелі түрде анықтауға және ықтимал шешімдерді ұсынуға көмектеседі.', 'В некоторых дворах и общественных пространствах Алматы уровень благоустройства недостаточен. Низкое качество пешеходных дорожек, нехватка зелени и мест отдыха влияют на повседневную жизнь жителей. Отсутствие условий для безбарьерного передвижения может создавать трудности для пожилых людей, детей и маломобильных граждан. Выявление проблем территории и поиск решений требуют времени и специальных знаний. UrbanScan AI упрощает этот процесс, помогая систематизировать видимые недостатки и предложить возможные решения.', 'Some courtyards and public spaces in Almaty lack adequate amenities and landscaping. Poor pedestrian paths, limited greenery and a shortage of seating affect residents’ everyday lives. A lack of barrier-free access can create difficulties for older people, children and people with limited mobility. Identifying site problems and finding improvements takes time and specialized knowledge. UrbanScan AI simplifies this process by helping users systematically identify visible issues and explore possible solutions.'),
    'audience': ('Платформа сәулет факультетінің студенттеріне, сәулетшілерге, урбанистерге, ландшафт дизайнерлеріне және қала тұрғындарына арналған. Студенттер оны оқу жобаларында аумақты зерттеу және жобалық идеяларын негіздеу үшін пайдалана алады. Сәулетшілер мен дизайнерлер бастапқы талдау жүргізіп, абаттандырудың концептуалдық шешімдерін қарастыра алады. Қалалық ортаны дамыту мамандары үшін сервис мәселелерді алдын ала жүйелеуге көмектесетін қосымша құрал бола алады. Қала тұрғындары өз аулаларының жағдайын бағалап, оны жақсарту бойынша ұсыныстар ала алады.', 'Платформа предназначена для студентов архитектурных факультетов, архитекторов, урбанистов, ландшафтных дизайнеров и жителей города. Студенты могут использовать её для исследования территории и обоснования учебных проектных идей. Архитекторы и дизайнеры могут проводить предварительный анализ и рассматривать концептуальные решения благоустройства. Для специалистов по развитию городской среды сервис может служить дополнительным инструментом систематизации проблем. Жители города могут оценить состояние своего двора и получить рекомендации по его улучшению.', 'The platform is designed for architecture students, architects, urban planners, landscape designers and city residents. Students can use it to study sites and support design ideas in academic projects. Architects and designers can conduct preliminary assessments and explore conceptual improvements. Urban development professionals can use it as an additional tool for organizing site issues. Residents can assess their courtyards and receive suggestions for improvement.'),
    'research_title': ('Біздің зерттеуіміз', 'Наше исследование', 'Our research'),
    'research_source': ('Дереккөз: ARCHIQueens командасының КТ2 аясында Google Forms арқылы жүргізген сауалнамасы.', 'Источник: опрос команды ARCHIQueens в Google Forms в рамках КТ2.', 'Source: the ARCHIQueens team’s Google Forms survey conducted for KT2.'),
}


def t(key):
    return TEXT[key][('KZ','RU','EN').index(st.session_state.get('lang','KZ'))]


def secret(key, default=''):
    try:
        return st.secrets.get(key, default)
    except (FileNotFoundError, KeyError):
        return default


def owner():
    # Stable authenticated Google subject; never use a user-entered email as identity.
    if not st.user.is_logged_in:
        return None
    sub = st.user.get('sub')
    return 'google:' + hashlib.sha256(str(sub).encode()).hexdigest() if sub else None


def db(method, table, params=None, payload=None):
    # Accept a Supabase project URL or the Data API URL copied from its dashboard.
    url = str(secret('SUPABASE_URL')).strip().rstrip('/')
    if url.endswith('/rest/v1'):
        url = url[:-len('/rest/v1')]
    key = str(secret('SUPABASE_SECRET_KEY')).strip()
    log = logging.getLogger('urbanscan.database')
    u = urlparse(url)
    if (u.scheme != 'https' or not u.hostname or
            not u.hostname.endswith('.supabase.co') or
            u.username or u.password or u.port or u.path or u.query or u.fragment):
        log.error('URBAN_DB: invalid SUPABASE_URL; use the project HTTPS URL')
        raise ValueError('Invalid database URL')
    if not key or key.startswith('sb_publishable_'):
        log.error('URBAN_DB: missing secret key or publishable key used instead')
        raise ValueError('Database secret key required')
    if table not in {
                'urban_public_analyses',
                'urban_analysis_votes',
        'urban_analysis_counts',
        'urban_history',
        'urban_support',
        'urban_profiles',
        'urban_chat_threads',
        'urban_chat_messages',
        'urban_v6_profiles',
        'urban_v6_projects',
        'urban_v6_notes',
        'urban_v6_visuals',
        'urban_v6_likes',
        'urban_v6_like_counts'
    }:
        raise ValueError('Unknown database table')
    headers = {'apikey': key, 'Content-Type': 'application/json', 'Prefer': 'return=minimal'}
    if not key.startswith('sb_secret_'):
        headers['Authorization'] = 'Bearer ' + key
    try:
        response = requests.request(method, url + '/rest/v1/' + table,
                                    headers=headers, params=params, json=payload,
                                    timeout=12, allow_redirects=False)
    except requests.RequestException as exc:
        log.error('URBAN_DB: %s %s network failure (%s)', method, table, type(exc).__name__)
        raise ValueError('Database connection failed') from None
    if not 200 <= response.status_code < 300:
        try:
            body = response.json()
            code = str(body.get('code', '')) if isinstance(body, dict) else ''
        except ValueError:
            code = ''
        if not re.fullmatch(r'(?:PGRST[0-9]{3}|[0-9A-Z]{5})', code):
            code = 'unknown'
        # Never log the raw response, API key, user ID or personal messages.
        log.error('URBAN_DB: %s %s HTTP %s code=%s', method, table, response.status_code, code)
        raise ValueError('Database request failed')
    if not response.content:
        return None
    try:
        return response.json()
    except ValueError:
        log.error('URBAN_DB: %s %s invalid JSON response', method, table)
        raise ValueError('Invalid database response') from None


def render_account(set_page):
    st.title(t('account'))
    if owner():
        st.subheader(t('welcome'))
        st.text(str(st.user.get('name') or st.user.get('email') or 'Google'))
        st.button(t('history'), key='account_history', use_container_width=True, on_click=set_page, args=('history',))
        if st.button(t('logout'), key='account_logout'):
            st.logout()
    else:
        st.subheader(t('welcome'))
        st.info(t('guest_desc'))
        if st.button(t('login'), key='google_login', type='primary', use_container_width=True):
            if secret('auth'):
                st.login()
            else:
                st.warning(t('not_ready'))
        st.button(t('continue'), key='guest_continue', use_container_width=True, on_click=set_page, args=('analysis',))


def save_result(result, lang, current_input):
    uid = owner()
    if not uid or not result or not result.get('is_urban'):
        return
    st.caption(t('save_note'))
    fingerprint = hashlib.sha256(repr((uid,current_input,lang,result)).encode()).hexdigest()
    saved = st.session_state.setdefault('portal_saved', set())
    if fingerprint in saved:
        st.success(t('saved')); return
    if st.button(t('save'), key='save_history_'+fingerprint[:16], use_container_width=True):
        try:
            db('POST','urban_history',payload={'id':str(uuid.uuid4()),'owner_id':uid,'lang':lang,'result':result})
            saved.add(fingerprint)
            st.success(t('saved'))
        except (requests.RequestException, ValueError):
            st.error(t('db_error'))


def render_history(tr, set_page):
    st.title(t('history'))
    uid = owner()
    if not uid:
        st.info(t('login_needed'))
        st.button(t('account'), key='history_login', on_click=set_page, args=('account',))
        return
    try:
        rows = db('GET','urban_history',{'select':'id,created_at,lang,result','owner_id':'eq.'+uid,'order':'created_at.desc','limit':50}) or []
    except (requests.RequestException, ValueError):
        st.error(t('db_error')); return
    if not rows:
        st.info(t('empty')); return
    for row in rows:
        result = row['result']
        scores = [result[k]['score'] for k in ('green','access','comfort','safety')]
        total = round(sum(scores)/4) if all(v is not None for v in scores) else None
        with st.expander(str(row['created_at'])[:16].replace('T',' ')+' UTC · '+row['lang']+' · '+(str(total)+'/100' if total is not None else '—')):
            st.text(result['description'])
            for k in ('green','access','comfort','safety'):
                st.write(tr(k)+': '+(str(result[k]['score'])+'/100' if result[k]['score'] is not None else '—'))
                st.text(result[k]['evidence'])
            for k in ('issues','recommendations'):
                st.subheader(tr(k))
                for item in result[k]:
                    st.text('• '+item)
            if st.checkbox(t('delete_confirm'), key='confirm_'+row['id']):
                if st.button(t('delete'), key='delete_'+row['id']):
                    try:
                        db('DELETE','urban_history',{'id':'eq.'+row['id'],'owner_id':'eq.'+uid})
                        st.rerun()
                    except (requests.RequestException, ValueError):
                        st.error(t('db_error'))


def render_support():
    st.title(t('support'))
    st.write(t('support_intro'))
    st.caption(t('support_privacy'))
    with st.form('support_form', clear_on_submit=False):
        contact = st.text_input(t('contact'), max_chars=254)
        message = st.text_area(t('message'), max_chars=2000)
        consent = st.checkbox(t('consent'))
        sent = st.form_submit_button(t('send'), type='primary')
    if sent:
        if not consent or len(message.strip()) < 10:
            st.warning(t('invalid'))
        elif time.monotonic() - st.session_state.get('support_last', -1000) < 60:
            st.warning(t('wait'))
        else:
            try:
                db('POST','urban_support',payload={'id':str(uuid.uuid4()),'owner_id':owner(),'contact':contact.strip(),'message':message.strip()})
                st.session_state.support_last = time.monotonic()
                st.success(t('sent'))
            except (requests.RequestException, ValueError):
                st.error(t('db_error'))
    st.header(t('faq'))
    for i in range(1,4):
        with st.expander(t('q'+str(i))):
            st.write(t('a'+str(i)))


def render_about_extra(tr, criteria_cards):
    st.write(t('research_more'))
    for title, body in [('mission_title', 'mission'), ('process_title', 'process')]:
        st.header(t(title))
        st.write(t(body))
    st.header(tr('method'))
    criteria_cards()
    st.warning(tr('limits'))
    st.header(t('difference_title'))
    st.write(t('difference'))
