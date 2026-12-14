"""Three-language material cards; public reference photographs with attribution."""
import hashlib
from html import escape
from urllib.parse import quote
import streamlit as st

# key, names, category, two-sentence description, uses, photo, author, license, thumbnail width
MATERIALS = [
('granite',('Гранит','Гранит','Granite'),('Табиғи тас','Природный камень','Natural stone'),('Гранит — берік табиғи тас, сыртқы кеңістіктерде жиі қолданылады. Жаяу жолдарға кедір-бұдыр, сырғанауға төзімді бетті таңдаған дұрыс.','Гранит — прочный природный камень для наружных пространств. Для дорожек выбирают шероховатую поверхность с проверенным сопротивлением скольжению.','Granite is a durable natural stone for outdoor spaces. Choose a textured finish with verified slip resistance for paths.'),('Жолдар, баспалдақтар','Дорожки, ступени','Paths, steps'),'REFERENCE granite tile 04 (Amal Kumar via Poly Haven).jpg','Amal Kumar / Poly Haven','CC0',960),
('paver',('Бетон брусчатка','Бетонная брусчатка','Concrete pavers'),('Бетон','Бетон','Concrete'),('Бетон брусчаткасы жеке элементтерден жиналатын төсем. Зақымдалған бөлігін ауыстыруға болады, бірақ дұрыс негіз бен дренаж қажет.','Бетонная брусчатка образует покрытие из отдельных элементов. Повреждённые элементы можно заменить, но необходимы правильное основание и дренаж.','Concrete pavers form a modular surface. Individual blocks can be replaced, but a suitable base and drainage are essential.'),('Тротуар, алаң','Тротуары, площади','Walkways, plazas'),'Walkway paved with cement blocks.jpg','W.carter','CC0',960),
('wood',('Термоағаш','Термодревесина','Thermowood'),('Ағаш','Дерево','Wood'),('Термиялық өңдеу ағаштың ылғалға байланысты өлшем өзгерісін азайта алады. Сыртқы жиһаз үшін сәйкес бекіткіштер мен күтім қажет.','Термообработка может уменьшать изменение размеров древесины при колебаниях влажности. Наружная мебель требует подходящего крепежа и ухода.','Thermal modification can reduce moisture-related dimensional movement in wood. Outdoor furniture requires appropriate fasteners and maintenance.'),('Орындық, терраса','Скамьи, настилы','Benches, decks'),'Thermoholz vergleich.JPG','Anubis100','CC BY-SA 3.0',960),
('corten',('Кортен болаты','Кортеновская сталь','Weathering steel'),('Металл','Металл','Metal'),('Кортен бетінде белгілі орта жағдайында қорғаныш патина қалыптасады. Су ағатын жерлердегі тот дақтары мен ылғалдың жиналуын жобада ескеру керек.','На кортеновской стали при подходящих условиях образуется защитная патина. В проекте учитывают ржавые стоки и застой влаги.','Weathering steel forms a protective patina under suitable conditions. Designs must account for rust runoff and trapped moisture.'),('Гүлсауыт, қоршау','Кашпо, экраны','Planters, screens'),'Rust-AH-2022.jpg','AndrewHenkelman','CC BY-SA 4.0',960),
('rubber',('Резеңке жабын','Резиновое покрытие','Rubber surfacing'),('Полимер','Полимер','Polymer'),('Серпімді резеңке жабын ойын және спорт алаңдарында қолданылады. Соққыны сіңіру қасиеті материалдың түріне, жүйе қалыңдығына және сынақ нәтижесіне байланысты.','Эластичное резиновое покрытие применяется на игровых и спортивных площадках. Амортизация зависит от состава, толщины системы и результатов испытаний.','Resilient rubber surfacing is used on playgrounds and sports areas. Impact attenuation depends on the composition, system thickness and test results.'),('Ойын алаңы','Детские площадки','Playgrounds'),'Rubber tiles.jpg','Shree Adinath Enterprises','CC BY-SA 4.0',960),
('permeable',('Су өткізгіш төсем','Водопроницаемое покрытие','Permeable paving'),('Бетон','Бетон','Concrete'),('Су өткізгіш төсем жауын суының жерге сіңуіне көмектеседі. Тиімділігі негізге, топыраққа және тұрақты күтімге байланысты.','Водопроницаемое мощение способствует инфильтрации дождевой воды. Эффективность зависит от основания, грунта и регулярного обслуживания.','Permeable paving supports rainwater infiltration. Performance depends on the base, soil and regular maintenance.'),('Аула, тұрақ','Дворы, парковки','Courtyards, parking'),'Permeable Pavers.jpg','Center for Neighborhood Technology','CC BY-SA 2.0',500),
('brick',('Кірпіш','Кирпич','Brick'),('Керамика','Керамика','Ceramic'),('Кірпіш кеңістікке жылы түс пен айқын фактура береді. Сыртқы ортаға арналған бұйымды аязға және ылғалға төзімділігі бойынша таңдайды.','Кирпич придаёт пространству тёплый цвет и выразительную фактуру. Для улицы выбирают изделие с подходящей морозо- и влагостойкостью.','Brick provides warm colour and a distinct texture. Exterior products should be selected for appropriate frost and moisture resistance.'),('Шағын қабырға, әрлеу','Стенки, облицовка','Low walls, cladding'),'Red-brick-wall-texture-clean.jpg','MartinThoma','CC0',960),
('steel',('Мырышталған болат','Оцинкованная сталь','Galvanized steel'),('Металл','Металл','Metal'),('Мырыш қабаты болатты коррозиядан қорғауға көмектеседі. Қималар, қосылыстар және жабынның бүтіндігі жобалау кезінде тексеріледі.','Цинковое покрытие защищает сталь от коррозии. При проектировании проверяют сечения, соединения и целостность покрытия.','A zinc coating helps protect steel from corrosion. Sections, connections and coating integrity must be checked during design.'),('Пергола, тірек','Перголы, опоры','Pergolas, supports'),'Texture - Galvanized metal.jpg','Andrew Beeston','CC BY 2.0',960),
]

def L(k,r,e): return (k,r,e)[{'KZ':0,'RU':1,'EN':2}.get(st.session_state.get('lang'),0)]
def idx(): return {'KZ':0,'RU':1,'EN':2}.get(st.session_state.get('lang'),0)
def title(): return L('Архитектуралық материалдар кітапханасы','Библиотека архитектурных материалов','Architectural materials library')
def intro():
    st.write(L('Сәулет пен абаттандыруға арналған материалдардың көрінісін, қасиеттерін және қолданылуын зерттеңіз. Бұл кітапхана жобаның бастапқы материал таңдауына көмектеседі.','Изучайте внешний вид, свойства и применение материалов для архитектуры и благоустройства. Библиотека помогает на этапе предварительного выбора.','Explore the appearance, properties and uses of architectural and landscape materials. This library supports early-stage material selection.'))
def photo(filename,width):
    f=filename.replace(' ','_');h=hashlib.md5(f.encode()).hexdigest();q=quote(f)
    return f'https://upload.wikimedia.org/wikipedia/commons/thumb/{h[0]}/{h[:2]}/{q}/{width}px-{q}'
def cards(rows):
    i=idx();html=[]
    for key,name,cat,desc,use,file,author,lic,width in rows:
        source='https://commons.wikimedia.org/wiki/File:'+quote(file.replace(' ','_'))
        url=photo(file,width)
        license_url='https://creativecommons.org/publicdomain/zero/1.0/' if lic=='CC0' else 'https://creativecommons.org/licenses/'+('by-sa' if 'BY-SA' in lic else 'by')+'/'+lic.split()[-1]+'/'
        html.append(f'<article class="usmat"><img loading="lazy" src="{escape(url,quote=True)}" alt="{escape(name[i],quote=True)}"><div class="usmatbody"><small>{escape(cat[i])}</small><h3>{escape(name[i])}</h3><p>{escape(desc[i])}</p><p><b>{escape(L("Қолданылуы","Применение","Uses"))}:</b> {escape(use[i])}</p><div class="usmatcredit"><a href="{escape(source,quote=True)}" target="_blank" rel="noopener noreferrer">{escape(author)} · Wikimedia Commons</a> · <a href="{license_url}" target="_blank" rel="noopener noreferrer">{escape(lic)}</a></div></div></article>')
    st.markdown('''<style>.usmatgrid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px}.usmat{border:1px solid var(--f-line,#e2d3c6);background:var(--f-card,#fff);border-radius:17px;overflow:hidden;box-shadow:0 5px 16px #40101f0b}.usmat img{width:100%;height:190px;object-fit:cover;display:block;background:#b98c6530}.usmatbody{padding:18px}.usmat h3{margin:7px 0 10px}.usmat small{color:var(--f-muted,#8a5b43)}.usmatcredit{font-size:11px;overflow-wrap:anywhere}.usmat p{font-size:14px;line-height:1.55}@media(max-width:850px){.usmatgrid{grid-template-columns:repeat(2,minmax(0,1fr))}}@media(max-width:500px){.usmatgrid{grid-template-columns:1fr}}</style><div class="usmatgrid">'''+''.join(html)+'</div>',unsafe_allow_html=True)

def render_featured(set_page):
    st.header(title());intro();cards(MATERIALS[:6]);st.button(L('Барлық материалдарды көру','Смотреть все материалы','View all materials'),key='usmat_all',type='primary',icon=':material/arrow_forward:',on_click=set_page,args=('materials',))

def render_materials():
    st.title(title());intro()
    q=st.text_input(L('Материал іздеу','Поиск материала','Search materials'),key='usmat_q').strip().casefold();i=idx()
    allcat=L('Барлығы','Все','All');cat=st.selectbox(L('Санат','Категория','Category'),[allcat]+sorted({x[2][i] for x in MATERIALS}),key='usmat_cat')
    rows=[x for x in MATERIALS if (cat==allcat or x[2][i]==cat) and (not q or q in ' '.join(x[1]+x[2]+x[3]+x[4]).casefold())]
    if rows: cards(rows)
    else: st.info(L('Материал табылмады','Материалы не найдены','No matching materials'))
    st.caption(L('Нақты техникалық қасиеттерді өндірушінің құжатынан тексеріңіз. Фотолар — материал үлгілері.','Проверяйте точные характеристики по документации производителя. Фотографии иллюстрируют материалы.','Verify technical properties against manufacturer documentation. Photographs illustrate materials.'))
