"""Localized home page workflow and feature overview for UrbanScan AI."""
import streamlit as st

LANGUAGES = ("KZ", "RU", "EN")
HEADINGS = (
    ("Жүйе қалай жұмыс істейді?", "Как работает система?", "How does it work?"),
    ("Платформаның мүмкіндіктері", "Возможности платформы", "Platform features"),
)
STEPS = (
    (("Фотосуретті жүктеңіз", "Загрузите фотографию", "Upload a photo"),
     ("Аумақтың анық фотосуретін жүктеп, қажет болса мекенжайын көрсетіңіз.", "Загрузите чёткую фотографию территории и при необходимости укажите адрес.", "Upload a clear site photo and optionally enter its address.")),
    (("ЖИ талдауын бастаңыз", "Запустите ИИ-анализ", "Start AI analysis"),
     ("ЖИ аумақтың көрінетін белгілерін төрт критерий бойынша алдын ала бағалайды.", "ИИ предварительно оценивает видимые признаки территории по четырём критериям.", "AI provides a preliminary assessment of visible site features using four criteria.")),
    (("Нәтижелерді зерттеңіз", "Изучите результаты", "Explore the results"),
     ("Бағалау диаграммасын, анықталған мәселелерді және жақсарту бойынша ұсыныстарды қараңыз.", "Изучите диаграмму оценок, выявленные проблемы и рекомендации по улучшению.", "Review the assessment chart, identified issues and improvement recommendations.")),
)
FEATURES = (
    ("radar", ("Radar Chart", "Radar Chart", "Radar Chart"),
     ("Төрт критерийдің бағаларын бір диаграммада салыстырыңыз.", "Сравните оценки по четырём критериям на одной диаграмме.", "Compare the four criterion scores on a single chart.")),
    ("sparkles", ("ЖИ визуализациясы", "ИИ-визуализация", "AI Visualization"),
     ("Ұсыныстар негізінде аумақтың жаңа концептуалдық көрінісін жасаңыз.", "Создайте концептуальный образ территории на основе рекомендаций.", "Generate a conceptual site visualization based on recommendations.")),
    ("compare", ("Before / After", "Before / After", "Before / After"),
     ("Бастапқы және ұсынылған көріністерді жүгірткі арқылы салыстырыңыз.", "Сравните исходное и предложенное изображения с помощью ползунка.", "Compare original and proposed images using a slider.")),
    ("calculator", ("Бюджет калькуляторы", "Калькулятор бюджета", "Budget Calculator"),
     ("Өзіңіз енгізген көлемдер мен бағалар бойынша болжамды шығынды есептеңіз.", "Рассчитайте ориентировочные расходы по введённым объёмам и ценам.", "Estimate costs using your own quantities and unit prices.")),
    ("bot", ("AI Architect", "AI Architect", "AI Architect"),
     ("Сәулет пен урбанистика бойынша ЖИ көмекшісінен кеңес алыңыз.", "Получите консультацию ИИ-помощника по архитектуре и урбанистике.", "Ask the AI assistant for architecture and urban planning guidance.")),
    ("pdf", ("PDF есеп", "PDF-отчёт", "PDF Report"),
     ("Дайын аумақтық талдау есебін PDF форматында жүктеңіз.", "Скачайте готовый отчёт об анализе территории в PDF.", "Download the completed site assessment as a PDF report.")),
    ("user", ("Жеке кабинет", "Личный кабинет", "My Account"),
     ("Google арқылы кіріп, жеке аватарыңызды орнатыңыз.", "Войдите через Google и установите свой аватар.", "Sign in with Google and set your profile avatar.")),
    ("history", ("Сұраныстар тарихы", "История запросов", "Request History"),
     ("Google арқылы кіргенде талдаулар мен ЖИ чаттарын сақтап, қайта қараңыз.", "После входа через Google сохраняйте и просматривайте анализы и ИИ-чаты.", "Sign in with Google to save and revisit analyses and AI chats.")),
)
# Original, lightweight line icons; no external dependencies.
ICONS = {
    "radar": '<path d="M12 2 22 12 12 22 2 12Z M12 7 17 12 12 17 7 12Z M12 2V22 M2 12H22"/>',
    "sparkles": '<path d="m12 3 2.5 6.5L21 12l-6.5 2.5L12 21l-2.5-6.5L3 12l6.5-2.5L12 3Z M20 2v4 M18 4h4"/>',
    "compare": '<rect x="2" y="4" width="20" height="16" rx="2"/><path d="M12 4v16 M5 15l4-4 3 3 M15 14l3-3 4 4"/>',
    "calculator": '<rect x="5" y="2" width="14" height="20" rx="2"/><path d="M8 6h8 M8 10h2 M14 10h2 M8 14h2 M14 14h2 M8 18h2 M14 18h2"/>',
    "bot": '<rect x="4" y="6" width="16" height="14" rx="3"/><path d="M12 2v4 M2 11v4 M22 11v4 M9 15h6"/><circle cx="9" cy="11" r=".7"/><circle cx="15" cy="11" r=".7"/>',
    "pdf": '<path d="M13 2H5v20h14V8Z M13 2v6h6 M12 10v7 M9 14l3 3 3-3"/>',
    "user": '<circle cx="12" cy="8" r="4"/><path d="M4 22v-2a8 8 0 0 1 16 0v2"/>',
    "history": '<path d="M3 12a9 9 0 1 1 3 6.7 M3 5v7h7 M12 7v5l3 2"/>',
}


def render_home_features(tile, tiles, number):
    lang = st.session_state.get("lang", "KZ")
    i = LANGUAGES.index(lang) if lang in LANGUAGES else 0
    st.header(HEADINGS[0][i])
    tiles([tile(title[i], desc[i], number(f"{n:02d}"))
           for n, (title, desc) in enumerate(STEPS, 1)], "three")
    st.header(HEADINGS[1][i])
    cards = []
    for icon, title, desc in FEATURES:
        svg = ('<svg viewBox="0 0 24 24" fill="none" stroke="#641D32" '
               'stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" '
               'aria-hidden="true">' + ICONS[icon] + '</svg>')
        cards.append(tile(title[i], desc[i], svg))
    tiles(cards, "two")
