"""Original educational material catalogue; qualitative properties, no fabricated test values."""
import streamlit as st
import urban_workspace as w
# category | KZ | RU | EN | KZ use/property | RU use/property | EN use/property
DATA = '''stone|Гранит|Гранит|Granite|Тозуға төзімді; сыртқы төсем, кедір-бұдыр бетті таңдаңыз.|Износостойкий; наружное мощение, выбирайте шероховатую поверхность.|Wear-resistant; outdoor paving, choose a textured finish.
stone|Мәрмәр|Мрамор|Marble|Сәндік қаптама; қышқылға сезімтал.|Декоративная облицовка; чувствителен к кислотам.|Decorative cladding; sensitive to acids.
stone|Әктас|Известняк|Limestone|Қаптама; аязға төзімді марканы тексеріңіз.|Облицовка; проверяйте морозостойкость марки.|Cladding; verify frost resistance.
stone|Құмтас|Песчаник|Sandstone|Қасбет пен бақ жолдары; кеуектілігі әртүрлі.|Фасады и садовые дорожки; пористость различается.|Facades and garden paths; variable porosity.
stone|Базальт|Базальт|Basalt|Қатты тас; төсем және жиектастар.|Твёрдый камень; мощение и бордюры.|Hard stone; paving and kerbs.
stone|Травертин|Травертин|Travertine|Кеуекті сәндік қаптама; күтім қажет.|Пористая декоративная облицовка; требует ухода.|Porous decorative cladding; needs maintenance.
stone|Тақтатас|Сланец|Slate|Қабатты тас; шатыр және қаптама.|Слоистый камень; кровля и облицовка.|Layered stone; roofing and cladding.
stone|Малтатас|Галька|Pebbles|Сәндік төсем; қолжетімді жолға бос күйінде жарамайды.|Декоративная отсыпка; россыпь не подходит для доступных маршрутов.|Decorative aggregate; loose stones are unsuitable for accessible routes.
concrete|Монолитті бетон|Монолитный бетон|Cast-in-place concrete|Құрылым және тіреу қабырғасы; арматура жобамен таңдалады.|Конструкции и подпорные стены; армирование по проекту.|Structures and retaining walls; reinforcement by design.
concrete|Темірбетон|Железобетон|Reinforced concrete|Жүк көтеретін элементтер; инженерлік есеп қажет.|Несущие элементы; требуется расчёт.|Load-bearing elements; engineering design required.
concrete|Архитектуралық бетон|Архитектурный бетон|Architectural concrete|Көрінетін беттер мен орындықтар; қалып сапасы маңызды.|Видимые поверхности и скамьи; важна опалубка.|Exposed surfaces and benches; formwork quality matters.
concrete|Бетон брусчатка|Бетонная брусчатка|Concrete pavers|Жолдар; негіз бен жіктер дұрыс жасалуы керек.|Дорожки; важны основание и швы.|Paths; base and joints matter.
concrete|Су өткізгіш бетон|Водопроницаемый бетон|Pervious concrete|Су сіңіру; бітелуден тазарту қажет.|Инфильтрация; нужна очистка от засорения.|Infiltration; requires cleaning against clogging.
concrete|Шыныталшықты бетон|Стеклофибробетон|GFRC|Жұқа қаптама және сәндік пішіндер.|Тонкая облицовка и декоративные формы.|Thin cladding and decorative shapes.
concrete|Газбетон|Газобетон|Aerated concrete|Жеңіл қабырға блогы; ылғалдан қорғау қажет.|Лёгкий стеновой блок; защита от влаги.|Lightweight wall block; protect from moisture.
concrete|Терраццо|Терраццо|Terrazzo|Сәндік еден; сыртқы нұсқаның тайғанауын тексеріңіз.|Декоративный пол; проверяйте скольжение наружного варианта.|Decorative flooring; verify outdoor slip resistance.
wood|Қарағай|Сосна|Pine|Жеңіл өңделеді; сыртта қорғаныш қажет.|Легко обрабатывается; снаружи требует защиты.|Easy to work; outdoor protection required.
wood|Балқарағай|Лиственница|Larch|Террасалар; сапа мен бекітпені таңдаңыз.|Террасы; учитывайте сорт и крепёж.|Decks; select grade and fasteners.
wood|Емен|Дуб|Oak|Тығыз ағаш; жиһаз, қаптама.|Плотная древесина; мебель, облицовка.|Dense timber; furniture and cladding.
wood|Шаған|Ясень|Ash|Сәндік жиһаз; өңделмеген ағашты ылғалдан қорғаңыз.|Декоративная мебель; защищайте необработанную древесину от влаги.|Decorative furniture; protect untreated wood from moisture.
wood|Термиялық ағаш|Термодревесина|Thermowood|Тұрақтырақ өлшем; сыртқы қаптама.|Повышенная размерная стабильность; наружная облицовка.|Improved dimensional stability; outdoor cladding.
wood|Желімделген ағаш|Клеёная древесина|Glulam|Пергола мен арқалық; инженерлік есеп керек.|Перголы и балки; нужен инженерный расчёт.|Pergolas and beams; engineering design required.
wood|Айқас желімделген ағаш|CLT-панели|CLT panels|Қабырға және жабын; өрт пен ылғалды ескеріңіз.|Стены и перекрытия; учитывайте огонь и влагу.|Walls and floors; consider fire and moisture.
wood|Фанера|Фанера|Plywood|Панельдер; сыртқы ортаға лайық түрін таңдаңыз.|Панели; выбирайте наружный класс.|Panels; select exterior-rated grade.
wood|Ағаш-полимер композиті|ДПК|Wood-plastic composite|Терраса; жылулық кеңеюді ескеріңіз.|Настил; учитывайте тепловое расширение.|Decking; allow thermal expansion.
metal|Көміртекті болат|Углеродистая сталь|Carbon steel|Қаңқа; коррозиядан қорғаныш қажет.|Каркасы; нужна антикоррозионная защита.|Frames; corrosion protection required.
metal|Мырышталған болат|Оцинкованная сталь|Galvanized steel|Сыртқы тіректер; жабынды зақымдамаңыз.|Наружные опоры; берегите покрытие.|Outdoor supports; protect the coating.
metal|Тот баспайтын болат|Нержавеющая сталь|Stainless steel|Қоршаулар; ортаға сәйкес марка керек.|Ограждения; марка по среде эксплуатации.|Railings; select grade for exposure.
metal|Кортен болаты|Кортеновская сталь|Weathering steel|Сәндік панельдер; тот ағындары мен ылғалды ескеріңіз.|Декоративные панели; учитывайте ржавые потёки и влагу.|Decorative panels; consider rust runoff and moisture.
metal|Алюминий|Алюминий|Aluminium|Жеңіл қаптама, профиль; гальваникалық коррозияны ескеріңіз.|Лёгкая облицовка, профили; учитывайте гальваническую коррозию.|Light cladding and profiles; consider galvanic corrosion.
metal|Мыс|Медь|Copper|Шатыр, қаптама; уақыт өте патина түзеді.|Кровля, облицовка; со временем образует патину.|Roofing and cladding; develops patina.
metal|Шойын|Чугун|Cast iron|Сәндік тіректер; соққыдан морт сынуы мүмкін.|Декоративные опоры; может быть хрупким при ударе.|Decorative supports; can be brittle under impact.
metal|Перфорацияланған металл|Перфорированный металл|Perforated metal|Күннен қорғайтын экрандар; бекіту мен жел есебі қажет.|Солнцезащитные экраны; расчёт крепежа и ветра.|Sun screens; design fasteners and wind loads.
ceramic|Керамикалық кірпіш|Керамический кирпич|Clay brick|Қабырға; аязға төзімділік пен ерітіндіні тексеріңіз.|Стены; проверяйте морозостойкость и раствор.|Walls; verify frost resistance and mortar.
ceramic|Клинкер|Клинкер|Clinker brick|Қасбет, төсем; тығыз керамика.|Фасады и мощение; плотная керамика.|Facades and paving; dense ceramic.
ceramic|Керамогранит|Керамогранит|Porcelain stoneware|Қаптама; сыртқы тайғанамайтын түрін таңдаңыз.|Облицовка; выбирайте наружный нескользкий вариант.|Cladding; choose slip-resistant outdoor grade.
ceramic|Терракота|Терракота|Terracotta|Қасбет пен сәндік бөлшектер; сіңіргіштігі әртүрлі.|Фасады и декор; разное водопоглощение.|Facades and ornaments; variable absorption.
ceramic|Керамикалық плитка|Керамическая плитка|Ceramic tile|Ішкі әрлеу; сыртқа аязға төзімді түрі керек.|Внутренняя отделка; снаружи нужен морозостойкий тип.|Interior finishes; outdoor frost-rated type required.
glass|Шыңдалған шыны|Закалённое стекло|Tempered glass|Қалқалар; сынғаннан кейін ұстап қалмайды.|Перегородки; после разрушения не удерживает осколки.|Partitions; does not retain fragments after breakage.
glass|Ламинатталған шыны|Многослойное стекло|Laminated glass|Қоршаулар; қабат сынықтарды ұстайды, есеп қажет.|Ограждения; прослойка удерживает осколки, нужен расчёт.|Barriers; interlayer retains fragments, design required.
glass|Шыны блок|Стеклоблок|Glass block|Жарық өткізетін қалқа; жүк көтермейтін нұсқалар.|Светопропускающие ненесущие перегородки.|Light-transmitting non-load-bearing partitions.
glass|Төмен эмиссиялы шыны|Низкоэмиссионное стекло|Low-E glass|Терезелерде жылу алмасуды азайтуға көмектеседі.|Помогает уменьшить теплопередачу через остекление.|Helps reduce heat transfer through glazing.
polymer|Поликарбонат|Поликарбонат|Polycarbonate|Жеңіл навес; УК қорғанысы мен кеңеюді тексеріңіз.|Лёгкие навесы; проверяйте УФ-защиту и расширение.|Light canopies; check UV protection and expansion.
polymer|Акрил|Акрил|Acrylic|Ақпараттық белгілер; сызаттарға сезімтал.|Информационные таблички; чувствителен к царапинам.|Signage; susceptible to scratching.
polymer|HDPE|ПНД|HDPE|Сыртқы жиһаз; жылулық кеңеюді ескеріңіз.|Уличная мебель; учитывайте температурное расширение.|Outdoor furniture; allow thermal expansion.
polymer|EPDM резеңкесі|EPDM-резина|EPDM rubber|Ойын алаңы; соққы сіңіру қабатын сертификатпен таңдаңыз.|Игровые площадки; проверяйте сертификацию ударопоглощения.|Playgrounds; verify impact-attenuation certification.
polymer|ПВХ мембранасы|ПВХ-мембрана|PVC membrane|Гидрооқшаулау; тігістердің сапасы маңызды.|Гидроизоляция; важны сварные швы.|Waterproofing; welded seam quality matters.
polymer|Шыныталшықты пластик|Стеклопластик|FRP|Жеңіл сәндік пішіндер; өрт сипаттамасын тексеріңіз.|Лёгкие декоративные формы; проверяйте пожарные свойства.|Light decorative forms; check fire performance.
land|Асфальтбетон|Асфальтобетон|Asphalt concrete|Жолдар; ыстық пен дренажды ескеріңіз.|Дорожное покрытие; учитывайте нагрев и дренаж.|Road surfacing; consider heat and drainage.
land|Тығыздалған қиыршықтас|Уплотнённый щебень|Compacted gravel|Саябақ жолы; тұрақтылығы мен қолжетімділігін тексеріңіз.|Парковые дорожки; проверяйте устойчивость и доступность.|Park paths; verify stability and accessibility.
land|Қабық мульчасы|Кора-мульча|Bark mulch|Өсімдік түбі; мерзімді жаңарту қажет.|Приствольные зоны; нужно периодически обновлять.|Plant beds; periodically replenish.
land|Көгал торы|Газонная решётка|Grass grid pavers|Жасыл автотұрақ; негіз және өсімдік күтімі маңызды.|Зелёные парковки; важны основание и уход.|Green parking; base and vegetation care matter.
land|Геотекстиль|Геотекстиль|Geotextile|Топырақ қабаттарын бөлу; су өткізгіштігін таңдаңыз.|Разделение слоёв грунта; выбирайте водопроницаемость.|Soil layer separation; select permeability.
land|Габион|Габион|Gabion|Тас толтырылған тор; тұрақтылық есебі қажет.|Камень в сетке; требуется расчёт устойчивости.|Stone-filled mesh; stability design required.
land|Керамзит|Керамзит|Expanded clay|Жеңіл толтырғыш; дренажға жағдайға сай қолданылады.|Лёгкий заполнитель; дренаж по условиям проекта.|Lightweight aggregate; drainage as appropriate.
insulation|Тас мақта|Каменная вата|Stone wool|Жылу және дыбыс оқшаулау; ылғалдан қорғаңыз.|Тепло- и звукоизоляция; защищайте от влаги.|Thermal and acoustic insulation; protect from moisture.
insulation|Шыны мақта|Стекловата|Glass wool|Жылу оқшаулау; монтажда қорғаныш құралдары керек.|Теплоизоляция; при монтаже нужна защита.|Thermal insulation; installation protection needed.
insulation|XPS|Экструдированный пенополистирол|XPS|Ылғалға төзімді оқшаулау; өрт талаптарын ескеріңіз.|Влагостойкая изоляция; учитывайте пожарные требования.|Moisture-resistant insulation; consider fire requirements.
insulation|Көбік шыны|Пеностекло|Foam glass|Қатты ұяшықты оқшаулау; жобаға сай таңдау.|Жёсткая ячеистая изоляция; выбор по проекту.|Rigid cellular insulation; select for project.
insulation|Тығын|Пробка|Cork|Табиғи оқшаулағыш; ылғал мен өрт қасиеттерін тексеріңіз.|Натуральный изолятор; проверяйте влагу и огнестойкость.|Natural insulation; check moisture and fire properties.
'''
CATS={'stone':('Табиғи тас','Природный камень','Natural stone'),'concrete':('Бетон және композиттер','Бетон и композиты','Concrete and composites'),'wood':('Ағаш','Древесина','Wood'),'metal':('Металл','Металл','Metal'),'ceramic':('Керамика','Керамика','Ceramics'),'glass':('Шыны','Стекло','Glass'),'polymer':('Полимерлер','Полимеры','Polymers'),'land':('Абаттандыру','Благоустройство','Landscaping'),'insulation':('Оқшаулағыштар','Изоляция','Insulation')}
ROWS=[line.split('|') for line in DATA.strip().splitlines()]

def render():
    i={'KZ':0,'RU':1,'EN':2}.get(st.session_state.get('lang'),0)
    st.title(w.tr('materials')); st.caption((f'{len(ROWS)} материал · Оқу каталогы. Нақты сипаттамалар өндіруші мен маркаға тәуелді.',f'{len(ROWS)} материалов · Учебный каталог. Точные свойства зависят от производителя и марки.',f'{len(ROWS)} materials · Educational catalogue. Exact properties depend on product and grade.')[i])
    a,b=st.columns(2)
    with a: q=st.text_input(w.tr('search'),key='v6_mat_search').casefold().strip()
    with b: cat=st.selectbox(('Санат','Категория','Category')[i],['all']+list(CATS),format_func=lambda k:w.tr('all') if k=='all' else CATS[k][i])
    found=[r for r in ROWS if (cat=='all' or r[0]==cat) and (not q or q in ' '.join(r[1:]).casefold())]
    st.caption(f'{len(found)} / {len(ROWS)}')
    if not found: st.info(w.tr('empty'))
    cols=st.columns(3)
    for n,r in enumerate(found):
        with cols[n%3]:
            with st.container(border=True):
                st.caption(CATS[r[0]][i]); st.subheader(r[1+i]); st.write(r[4+i])
