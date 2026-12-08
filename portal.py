"""Account, persistent opt-in text history, support and expanded project page."""
import hashlib
import time
import uuid
from urllib.parse import urlparse
import requests
import streamlit as st

TEXT = {
 'history': ('Талдау тарихы','История запросов','Analysis history'),
 'account': ('Жеке кабинет','Личный кабинет','My account'),
 'support': ('Қолдау қызметі','Служба поддержки','Support'),
 'learn': ('Жоба туралы','О проекте','About the project'),
 'edition': ('01 / ҚАЛАЛЫҚ ОРТАНЫ ТАЛДАУ','01 / АНАЛИЗ ГОРОДСКОЙ СРЕДЫ','01 / URBAN ENVIRONMENT ANALYSIS'),
 'stage_note': ('Фотосурет негізіндегі алдын ала ЖИ бағасы. Кәсіби сараптаманы алмастырмайды.','Предварительная ИИ-оценка по фотографии. Не заменяет профессиональную экспертизу.','Preliminary AI assessment from a photo. Not a substitute for professional assessment.'),
 'welcome': ('Қош келдіңіз!','Добро пожаловать!','Welcome!'),
 'guest': ('Қонақ режимі','Гостевой режим','Guest mode'),
 'guest_desc': ('Қонақ ретінде талдау мен PDF жүктеу қолжетімді. Тарих сақталмайды. Талдауға кіру коды қажет.','Гость может анализировать и скачивать PDF. История не сохраняется. Для анализа нужен код доступа.','Guests can analyze and download PDFs. History is not saved. Analysis requires the access code.'),
 'login': ('Google арқылы кіру','Войти через Google','Sign in with Google'),
 'continue': ('Қонақ ретінде жалғастыру','Продолжить как гость','Continue as guest'),
 'logout': ('Аккаунттан шығу','Выйти из аккаунта','Sign out'),
 'login_needed': ('Тарихты сақтау және көру үшін Google арқылы кіріңіз.','Войдите через Google для сохранения и просмотра истории.','Sign in with Google to save and view history.'),
 'not_ready': ('Бұл қызмет әлі бапталмаған. Әзірлеушіге хабарласыңыз.','Сервис ещё не настроен. Обратитесь к разработчику.','This service is not configured. Contact the developer.'),
 'db_error': ('Деректерді сақтау немесе алу мүмкін болмады. Кейін қайталап көріңіз.','Не удалось сохранить или получить данные. Повторите позже.','Could not save or retrieve data. Try again later.'),
 'save': ('Осы нәтижені тарихқа сақтау','Сохранить этот результат в истории','Save this result to history'),
 'save_note': ('Тек мәтіндік талдау, бағалар, тіл және уақыт сақталады. Фото мен мекенжай жеке өріс ретінде сақталмайды; ЖИ мәтінінде олар кездесу мүмкін.','Сохраняются текст анализа, оценки, язык и время. Фото и адрес отдельными полями не сохраняются; они могут встречаться в тексте ИИ.','Only result text, scores, language and time are stored. Photo and address are not stored as separate fields; they may appear in AI text.'),
 'saved': ('Талдау тарихқа сақталды.','Анализ сохранён в истории.','Analysis saved to history.'),
 'empty': ('Әзірге сақталған талдаулар жоқ.','Пока нет сохранённых анализов.','No saved analyses yet.'),
 'delete': ('Осы жазбаны өшіру','Удалить эту запись','Delete this record'),
 'delete_confirm': ('Өшіруді растау','Подтвердить удаление','Confirm deletion'),
 'deleted': ('Жазба өшірілді.','Запись удалена.','Record deleted.'),
 'support_intro': ('Қате, ұсыныс немесе сұрағыңыз болса, командаға хабарлама жіберіңіз.','Отправьте команде сообщение об ошибке, предложение или вопрос.','Send the team a bug report, suggestion or question.'),
 'contact': ('Жауап алуға арналған email (міндетті емес)','Email для ответа (необязательно)','Reply email (optional)'),
 'message': ('Хабарлама','Сообщение','Message'),
 'send': ('Хабарлама жіберу','Отправить сообщение','Send message'),
 'support_privacy': ('Хабарлама мен байланыс дерегі командаға көрінеді және деректер қорында сақталады. Құпия сөздер мен API кілттерін жазбаңыз.','Сообщение и контакт видны команде и сохраняются в базе. Не указывайте пароли и API-ключи.','The team can see your message and contact, which are stored in the database. Do not include passwords or API keys.'),
 'consent': ('Хабарламамды командаға жіберуге келісемін.','Согласен отправить сообщение команде.','I agree to send my message to the team.'),
 'sent': ('Хабарлама қабылданды. Команда оны деректер қорынан қарайды.','Сообщение принято. Команда увидит его в базе данных.','Message received. The team can review it in the database.'),
 'invalid': ('Хабарлама кемінде 10 таңбадан тұруы және келісім белгіленуі керек.','Введите минимум 10 символов и подтвердите согласие.','Enter at least 10 characters and confirm consent.'),
 'wait': ('Келесі хабарламаны бір минуттан кейін жіберіңіз.','Следующее сообщение можно отправить через минуту.','Please wait a minute before sending another message.'),
 'faq': ('Жиі қойылатын сұрақтар','Частые вопросы','Frequently asked questions'),
 'q1': ('Неліктен жалпы баға шықпайды?','Почему нет общей оценки?','Why is there no overall score?'),
 'a1': ('Төрт критерийдің біріне дерек жеткіліксіз болса, жалпы балл есептелмейді.','Общий балл не рассчитывается, если по одному из критериев недостаточно данных.','The overall score is withheld if any criterion lacks sufficient evidence.'),
 'q2': ('PDF қалай жүктеледі?','Как скачать PDF?','How do I download the PDF?'),
 'a2': ('Сәтті талдаудан кейін PDF батырмасын басыңыз.','После успешного анализа нажмите кнопку PDF.','Click PDF after a successful analysis.'),
 'q3': ('Неліктен кіру коды қажет?','Зачем нужен код доступа?','Why is an access code required?'),
 'a3': ('ЖИ сұраныстары ақылы. Код жобаның API балансын қорғайды.','ИИ-запросы платные. Код защищает баланс API проекта.','AI calls cost money. The code protects the project API balance.'),
 'mission_title': ('Миссиямыз','Наша миссия','Our mission'),
 'mission': ('Қалалық ортаны алдын ала бағалауды сәулетшілерге, студенттерге және тұрғындарға түсінікті әрі қолжетімді ету. Жоба Алматыдағы аулалар мен қоғамдық кеңістіктердің абаттандырылуын жақсарту идеясына негізделген.','Сделать предварительную оценку городской среды понятной и доступной архитекторам, студентам и жителям. Проект основан на задаче улучшения благоустройства дворов и общественных пространств Алматы.','Make preliminary urban assessment accessible to architects, students and residents. The project focuses on improving courtyards and public spaces in Almaty.'),
 'process_title': ('UrbanScan AI қалай жұмыс істейді?','Как работает UrbanScan AI?','How does UrbanScan AI work?'),
 'process': ('Пайдаланушы фотосурет жүктейді. Python суретті тексеріп, OpenAI API-ға жібереді. ЖИ көрінетін белгілерді төрт критериймен бағалайды, мәселелер мен ұсыныстарды береді. Нәтиже PDF есебі ретінде жүктеледі.','Пользователь загружает фото. Python проверяет его и передаёт в OpenAI API. ИИ оценивает видимые признаки по четырём критериям, выявляет проблемы и предлагает улучшения. Результат доступен в PDF.','Users upload a photo. Python validates it and sends it to OpenAI API. AI assesses visible evidence using four criteria, identifies issues and suggests improvements. Results are available as a PDF.'),
 'research_more': ('КТ2 зерттеуі: 32 респондент, 10 сұрақ. 53,1% қолжетімділік мәселесін, 40,6% жарық пен орындықтардың жетіспеуін көрсеткен.','Исследование КТ2: 32 респондента, 10 вопросов. 53,1% отметили проблемы доступности, 40,6% — нехватку освещения и скамеек.','KT2 research: 32 respondents, 10 questions. 53.1% reported accessibility problems; 40.6% reported insufficient lighting and seating.'),
 'difference_title': ('Біздің ерекшелігіміз','Наше отличие','What makes us different'),
 'difference': ('ArcGIS Urban жоспарлауға, Mapillary көше суреттеріне, Google Street View панорамаларға бағытталған. UrbanScan AI бір фотосурет бойынша түсінікті алдын ала бағалау, мәселелер, ұсыныстар мен PDF есепті біріктіреді.','ArcGIS Urban ориентирован на планирование, Mapillary — на уличные снимки, Google Street View — на панорамы. UrbanScan AI объединяет предварительную оценку по одному фото, проблемы, рекомендации и PDF.','ArcGIS Urban focuses on planning, Mapillary on street imagery, and Google Street View on panoramas. UrbanScan AI combines preliminary assessment, issues, recommendations and PDF reporting from a single photo.'),
 'future_title': ('Алдағы даму','Дальнейшее развитие','Future development'),
 'future': ('Ұсыныстар бойынша концептуалдық визуализация, телефон арқылы кіру және нақты пайдаланушылармен тестілеу. Бұл мүмкіндіктер әзірге жоспарланған.','Концептуальная визуализация рекомендаций, вход по телефону и тестирование с пользователями. Эти возможности пока запланированы.','Conceptual visualization of recommendations, phone sign-in and user testing are planned.'),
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
    url = str(secret('SUPABASE_URL')).rstrip('/')
    key = str(secret('SUPABASE_SECRET_KEY'))
    u = urlparse(url)
    if u.scheme != 'https' or not u.hostname or not u.hostname.endswith('.supabase.co') or not key:
        raise ValueError('Database not configured')
    headers = {'apikey': key, 'Content-Type': 'application/json', 'Prefer':'return=minimal'}
    # Legacy service-role JWTs use Authorization; new sb_secret keys use apikey only.
    if not key.startswith('sb_secret_'):
        headers['Authorization'] = 'Bearer ' + key
    response = requests.request(method, url+'/rest/v1/'+table, headers=headers, params=params, json=payload, timeout=12)
    response.raise_for_status()
    return response.json() if response.content else None


def render_account(set_page):
    st.title(t('account'))
    if owner():
