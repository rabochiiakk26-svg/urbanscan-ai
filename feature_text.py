"""Localized labels for UrbanScan AI extensions."""
# Each tuple is Kazakh, Russian, English.
TEXT = {
    'radar': ('Қалалық орта сапасының диаграммасы','Диаграмма качества городской среды','Urban quality radar'),
    'radar_note': ('Диаграмма фотосурет бойынша алдын ала бағаларды көрсетеді.','Диаграмма показывает предварительные оценки по фотографии.','The radar shows preliminary photo-based scores.'),
    'missing': ('Бағаланбаған критерийлер бос қалдырылды. Толық контур тек төрт баға болғанда көрсетіледі.','Критерии без оценки пропущены. Контур строится только при наличии всех четырёх оценок.','Unscored criteria are omitted. A full polygon requires all four scores.'),
    'budget': ('Абаттандыру бюджеті','Бюджет благоустройства','Improvement budget'),
    'budget_note': ('Нақты мөлшер мен бірлік бағасын өзіңіз енгізіңіз. Бұл коммерциялық смета емес.','Введите реальные объёмы и цены за единицу. Это не коммерческая смета.','Enter your own quantities and unit prices. This is not a contractor quote.'),
    'item': ('Жұмыс немесе материал','Работа или материал','Work or material'),
    'qty': ('Саны / көлемі','Количество / объём','Quantity'),
    'price': ('Бірлік бағасы (₸)','Цена за единицу (₸)','Unit price (₸)'),
    'paving': ('Төсем (м²)','Покрытие (м²)','Paving (m²)'),
    'trees': ('Ағаштар (дана)','Деревья (шт.)','Trees (units)'),
    'benches': ('Орындықтар (дана)','Скамейки (шт.)','Benches (units)'),
    'lights': ('Шамдар (дана)','Светильники (шт.)','Lights (units)'),
    'ramp': ('Пандустар (дана)','Пандусы (шт.)','Ramps (units)'),
    'other': ('Басқа шығындар (₸)','Прочие расходы (₸)','Other costs (₸)'),
    'reserve': ('Резерв (%)','Резерв (%)','Contingency (%)'),
    'subtotal': ('Аралық сома','Промежуточная сумма','Subtotal'),
    'total': ('Жалпы болжамды бюджет','Общий предварительный бюджет','Total estimated budget'),
    'budget_limit': ('Жеткізу, монтаж, салық және жобалау құнын қажет болса басқа шығындарға қосыңыз.','При необходимости добавьте доставку, монтаж, налоги и проектирование в прочие расходы.','Include delivery, installation, tax and design in other costs when applicable.'),
    'budget_download': ('Бюджетті CSV ретінде жүктеу','Скачать бюджет в CSV','Download budget CSV'),
    'architect': ('AI Architect — сәулеттік көмекші','AI Architect — архитектурный помощник','AI Architect — design assistant'),
    'architect_note': ('Осы талдау бойынша сұрақ қойыңыз. Жауап алдын ала кеңес, кәсіби сараптама емес.','Задайте вопрос по этому анализу. Ответ — предварительная консультация, не экспертиза.','Ask about this assessment. Advice is preliminary, not a professional certification.'),
    'question': ('Мысалы: аумақты аз бюджетпен қалай жақсартуға болады?','Например: как улучшить территорию с небольшим бюджетом?','Example: how can the site be improved on a small budget?'),
    'ask': ('Сұрақ жіберу','Отправить вопрос','Send question'),
    'chat_cost': ('Әр сұрақ API балансынан есептеледі. Сұрақ пен талдау мәтіні OpenAI-ға жіберіледі.','Каждый запрос расходует баланс API. В OpenAI отправляются вопрос и текст анализа.','Each question uses API credits. The question and assessment text are sent to OpenAI.'),
    'chat_clear': ('Диалогты тазалау','Очистить диалог','Clear chat'),
    'chat_work': ('ЖИ жауап дайындауда...','ИИ готовит ответ...','Preparing an answer...'),
    'chat_empty': ('Сұрақ жазыңыз.','Введите вопрос.','Enter a question.'),
    'chat_limit': ('Бұл талдау үшін сессиядағы 5 сұрақ лимитіне жеттіңіз.','Достигнут лимит 5 запросов за сессию для этого анализа.','The 5-question session limit for this assessment has been reached.'),
    'config': ('API баптауларын тексеріңіз.','Проверьте настройки API.','Check API settings.'),
    'code': ('Дұрыс талдау кодын енгізіңіз.','Введите правильный код анализа.','Enter the correct analysis access code.'),
    'api_error': ('Жауап алынбады. API балансын, модельге рұқсатты және сервер журналын тексеріңіз. Қайталау ақылы болуы мүмкін.','Ответ не получен. Проверьте баланс API, доступ к модели и журнал сервера. Повтор может быть платным.','No answer received. Check API credits, model access and server logs. Retrying may cost credits.'),
    'auth_error': ('API кілтін немесе модельге рұқсатты тексеріңіз.','Проверьте API-ключ и доступ к модели.','Check API key and model access.'),
    'quota_error': ('API балансын немесе лимитін тексеріңіз.','Проверьте баланс API или лимит запросов.','Check API credits or rate limits.'),
    'compare': ('Дейін / Кейін — салыстыру','До / После — сравнение','Before / After comparison'),
    'slider': ('Бастапқы фотоның үлесі (%)','Доля исходной фотографии (%)','Original photo share (%)'),
    'compare_note': ('Сол жақ — бастапқы фото, оң жақ — ЖИ концепциясы. Ракурс пен пропорциялар дәл сәйкес келмеуі мүмкін.','Слева исходное фото, справа концепция ИИ. Ракурс и пропорции могут не совпадать.','Left: original; right: AI concept. Perspective and proportions may not align exactly.'),
}


def text(lang, key):
    return TEXT[key][{'KZ':0,'RU':1,'EN':2}.get(lang,0)]
