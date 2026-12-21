"""Server-side Streamlit gallery. Only explicitly shared content is displayed."""
import base64
import streamlit as st
import portal

V='urban_v6_visuals'
A='urban_public_analyses'
H='urban_history'
LIKES='urban_v6_likes'
COUNTS='urban_v6_like_counts'
KEYS=('green','access','comfort','safety')

def t(k,r,e):
    return {'KZ':k,'RU':r,'EN':e}.get(st.session_state.get('lang'),k)

def get(table,fields,**params):
    return portal.db('GET',table,dict(params,select=fields)) or []

def scores(result):
    out={}
    for k in KEYS:
        v=(result.get(k) or {}).get('score')
        if type(v) in (float,int) and 0<=v<=100:
            out[k]=v
    return out

def show_scores(values):
    labels=[t('Көгалдандыру','Озеленение','Greenery'),t('Қолжетімділік','Доступность','Access'),
            t('Жайлылық','Комфорт','Comfort'),t('Қауіпсіздік','Безопасность','Safety')]
    for key,label in zip(KEYS,labels):
        val=values.get(key)
        st.caption(label+' · '+('—' if val is None else str(val)+'/100'))
        if val is not None:
            st.progress(float(val)/100)

def photo(row):
    try:
        st.image(base64.b64decode(row['image_b64']),use_container_width=True)
    except Exception:
        st.warning(t('Сурет ашылмады','Изображение недоступно','Image unavailable'))
        return False
    return True

def likes(rows,uid):
    ids='in.('+','.join(str(r['id']) for r in rows)+')'
    try:
        counts={r['visual_id']:r['total'] for r in get(COUNTS,'visual_id,total',visual_id=ids)}
        mine={r['visual_id'] for r in get(LIKES,'visual_id',visual_id=ids,owner_id='eq.'+uid)} if uid else set()
        return counts,mine
    except Exception:
        st.caption(t('Лайктар уақытша қолжетімсіз.','Лайки временно недоступны.','Likes are unavailable.'))
        return None

def like_button(uid,rid,data):
    counts,mine=data
    if st.button(('♥ ' if rid in mine else '♡ ')+str(counts.get(rid,0)),key='cg_like_'+rid,disabled=not uid) and uid:
        if get(V,'id',id='eq.'+rid,published='eq.true'):
            if rid in mine:
                portal.db('DELETE',LIKES,{'visual_id':'eq.'+rid,'owner_id':'eq.'+uid})
            else:
                portal.db('POST',LIKES,payload={'visual_id':rid,'owner_id':uid})
        st.rerun()

def page(table,fields,scope,uid,**filters):
    key='cg_p_'+scope+'_'+str(uid)
    n=st.session_state.get(key,0)
    rows=get(table,fields,order='created_at.desc,id.desc',offset=n*6,limit=7,**filters)
    if not rows and n:
        st.session_state[key]=n-1
        st.rerun()
    if n or len(rows)>6:
        a,b=st.columns(2)
        if a.button(t('← Алдыңғы','← Назад','← Previous'),key=key+'prev',disabled=n==0):
            st.session_state[key]=n-1
            st.rerun()
        if b.button(t('Келесі →','Далее →','Next →'),key=key+'next',disabled=len(rows)<7):
            st.session_state[key]=n+1
            st.rerun()
    if not rows:
        empty(scope,uid)
    return rows[:6]

def feed(uid,visual):
    rows=(page(V,'id,title,image_b64,created_at','v',uid,published='eq.true') if visual else
          page(A,'id,title,summary,scores,created_at','a',uid))
    if not rows:
        return
    data=likes(rows,uid) if visual else None
    count=3 if visual else 2
    cols=st.columns(count)
    for i,r in enumerate(rows):
        with cols[i%count],st.container(border=True,key='cgcard_'+r['id']):
            if visual:
                photo(r)
            st.markdown('<div class="cgname">'+escape(r['title'])+'</div>',unsafe_allow_html=True)
            st.caption(str(r['created_at'])[:10])
            if visual and data:
                like_button(uid,r['id'],data)
            if not visual:
                st.text(r['summary'])
                show_scores(r['scores'])

def manage(uid,visual):
    if not uid:
        return
    owner='eq.'+uid
    rows=(page(V,'id,title,image_b64,published','mv',uid,owner_id=owner) if visual else
          page(H,'id,created_at,result','ma',uid,owner_id=owner))
    if not rows:
        return
    def label(i):
        r=rows[i]
        return str(i+1)+' · '+(r['title'] if visual else str(r['created_at'])[:16].replace('T',' ')+' UTC')
    index=st.selectbox(t('Жұмысты таңдаңыз','Выберите работу','Choose a work'),range(len(rows)),format_func=label,key='cg_pick_'+rows[0]['id'])
    row=rows[index]
    rid=row['id']
    cond={'owner_id':owner,'id':'eq.'+rid}
    key='cg_'+('v' if visual else 'a')+uid+rid
    if visual:
        st.text(row['title'])
        if not photo(row):
            return
        shared=row['published']
    else:
        existing=get(A,'title,summary,scores',**cond)
        shared=bool(existing)
        if shared:
            st.text(existing[0]['title'])
            st.text(existing[0]['summary'])
            show_scores(existing[0]['scores'])
    if shared:
        if st.button(t('Галереядан алып тастау','Снять с публикации','Unpublish'),key=key+'off'):
            if visual:
                portal.db('PATCH',V,cond,{'published':False})
            else:
                portal.db('DELETE',A,cond)
            st.rerun()
        return
    if not visual:
        result=row['result']
        st.caption(t('Жеке талдаудан үзінді','Фрагмент личного анализа','Private analysis excerpt'))
        st.text(result.get('description',''))
        for item in (result.get('recommendations') or [])[:3]:
            st.text('• '+str(item))
        st.subheader(t('Галереяда көрінетін ақпарат','Что увидят другие','Public preview'))
        show_scores(scores(result))
    with st.form(key):
        if not visual:
            title=st.text_input(t('Атауы','Название','Title'),max_chars=100)
            summary=st.text_area(t('Қысқаша талдау мен ұсыныстар','Краткий анализ и рекомендации','Summary and suggestions'),max_chars=900)
        consent=st.checkbox(t('Жеке деректер, мекенжай және танылатын беттер жоқ. Барлығына жариялауға келісемін.',
            'Нет личных данных, адреса и узнаваемых лиц. Согласен на открытую публикацию.',
            'No personal data, addresses or identifiable faces. I agree to public sharing.'))
        submit=st.form_submit_button(t('Галереяға жариялау','Опубликовать в галерее','Publish to gallery'))
    if submit:
        if not consent or (not visual and not (title.strip() and summary.strip())):
            st.warning(t('Өрістерді толтырып, келісімді белгілеңіз.','Заполните поля и подтвердите согласие.','Complete the fields and confirm consent.'))
            return
        if visual:
            portal.db('PATCH',V,cond,{'published':True})
        else:
            portal.db('POST',A,payload=dict(id=rid,owner_id=uid,title=title.strip(),summary=summary.strip(),scores=scores(result)))
        st.rerun()

from pathlib import Path
from html import escape

STYLE="""<style>
.cgcover{background-color:#40101f;background-size:cover;background-position:center 52%;padding:clamp(24px,4vw,66px);border-radius:20px;min-height:235px;display:flex;flex-direction:column;justify-content:center}
.cgcover strong{font:500 clamp(33px,4vw,76px)/1.1 Georgia,serif;color:#fff!important;letter-spacing:-.035em}
.cgcover span{color:#f4e8da!important;font:16px/1.55 Arial,sans-serif;max-width:460px;margin-top:16px}
.st-key-cg_tabs{gap:10px!important;flex-wrap:wrap!important;margin:8px 0}
.stApp .st-key-cg_tabs button,.stApp .st-key-cg_empty button{border-radius:28px!important;border:1px solid #b98c6566!important;padding:10px 20px!important;transition:transform .2s}
.stApp .st-key-cg_tabs button:hover,.st-key-cg_empty button:hover{transform:translateY(-2px)}
.stApp .st-key-cg_tabs button[kind=secondary]{background:#fffaf5!important;color:#641d32!important}
.stApp .st-key-cg_tabs button[kind=primary],.stApp .st-key-cg_empty button{background:#641d32!important;color:white!important}
.stApp :is(.st-key-cg_tabs,.st-key-cg_empty) button :is(p,span){color:inherit!important}
.st-key-cg_empty,.stApp [class*="st-key-cgcard_"]{background:var(--f-card,#fffaf6);border:1px solid #b98c6559!important;border-radius:20px!important;padding:clamp(16px,2vw,32px);box-shadow:0 8px 28px #40101f09}
.cgphotos{display:grid;grid-template-columns:1.3fr 1fr 1fr;gap:10px;height:clamp(220px,18vw,320px)}
.cgphotos div{background-size:cover;background-position:center;border-radius:12px;background-color:#b98c6544}
.cgphotos div:nth-child(2){margin-top:22px}.cgphotos div:last-child{margin-bottom:22px}
.cgname{font:600 24px/1.25 Georgia,serif;overflow-wrap:anywhere}
.st-key-cg_empty .cgname{font-size:clamp(25px,2.2vw,40px);max-width:580px}
.cgbody{max-width:540px;line-height:1.6;margin:13px 0;opacity:.86}
[class*="st-key-cgcard_"] img{border-radius:14px}
[class*="st-key-cgcard_"] [data-testid=stProgress] [role=progressbar]>div>div{background:#641d32}
@media(max-width:760px){.cgphotos{height:165px}.stApp .st-key-cg_tabs button{padding:7px 10px!important}.cgcover span{font-size:14px}.cgcover{min-height:190px}}
</style>"""

def image_url(name):
    root=Path(__file__).resolve().parent
    p=root/('navy_'+str(name)+'.webp')
    if not p.is_file():
        p=root/'assets'/'background.jpg'
    if not p.is_file():
        return 'none'
    mime='webp' if p.suffix=='.webp' else 'jpeg'
    return 'url(data:image/'+mime+';base64,'+base64.b64encode(p.read_bytes()).decode()+')'

def cover():
    heading=t('Қоғамдық галерея','Общая галерея','Community gallery')
    sub=t('Қала кеңістігін өзгертуге арналған идеяларды көріңіз және өз жобаңызбен бөлісіңіз.',
          'Посмотрите, как другие предлагают изменить город, и поделитесь своим проектом.',
          'Explore ideas for urban spaces and share your own project.')
    return f'<div class="cgcover" style="background-image:linear-gradient(90deg,#390e1ef7,#51172bbd 40%,#45112412 90%),{image_url("city")}"><strong role="heading" aria-level="1">{heading}</strong><span>{sub}</span></div>'

def photos():
    return '<div class="cgphotos" aria-hidden="true">'+''.join(f'<div style="background-image:{image_url(n)}"></div>' for n in (0,2,3))+'</div>'

def switch(i):
    st.session_state['cg_section']=i

def go(target):
    st.session_state['page']=target
    st.session_state.pop('nav_widget',None)
    st.session_state['future_drawer']=False

def empty(scope,uid):
    visual=scope in ('v','mv')
    if scope=='mv':
        title=t('Алғашқы визуализацияңызды жасаңыз','Создайте первую визуализацию','Create your first visualization')
        text=t('Визуализацияны жасап, «Менің визуализацияларым» бөліміне сақтаңыз. Содан кейін осы жерден жариялай аласыз.',
               'Сохраните результат в «Мои визуализации». Затем вернитесь сюда, чтобы выбрать изображение для публикации.',
               'Save your design to My visualizations. Then come back here to share it.')
    elif scope=='ma':
        title=t('Алғашқы талдауыңызды сақтаңыз','Сохраните первый анализ','Save your first analysis')
        text=t('Аумақтың фотосын жүктеп, талдау нәтижесін тарихқа сақтаңыз. Мұнда төрт баға мен өзіңіз жазған қысқаша мәтінді жариялай аласыз.',
               'Загрузите фото и сохраните анализ в истории. Здесь можно опубликовать четыре оценки и ваш краткий текст.',
               'Upload a photo and save the analysis to history. Share the four scores and a summary you write.')
    else:
        title=t('Алғашқы визуализацияны күтеміз','Здесь появятся визуализации','No visualizations published yet') if visual else t('Әзірге жарияланған талдау жоқ','Здесь появятся анализы','No analyses published yet')
        text=t('Өз жұмысыңызды бірінші болып жариялаңыз.','Поделитесь своей работой первым.','Be the first to share your work.') if uid else t('Өз жұмысыңызды жариялау үшін аккаунтқа кіріңіз.','Войдите, чтобы поделиться своей работой.','Sign in to share your own work.')
    with st.container(key='cg_empty'):
        a,b=st.columns([1.1,1],vertical_alignment='center',gap='large')
        with a:
            st.markdown(photos(),unsafe_allow_html=True)
        with b:
            st.markdown(f'<div class="cgname">{title}</div><div class="cgbody">{text}</div>',unsafe_allow_html=True)
            if not uid:
                st.button(t('Кіру','Войти','Sign in'),on_click=go,args=('account',))
            elif scope in ('v','a'):
                st.button(t('Жұмыс жариялау','Опубликовать работу','Share work'),on_click=switch,args=(2 if visual else 3,))
            else:
                label=t('Визуализацияға өту','К визуализации','Open visualization') if visual else t('Талдауды бастау','Начать анализ','Start analysis')
                st.button(label,icon=':material/arrow_forward:',on_click=go,args=('visualization' if visual else 'analysis',))

def render_gallery():
    uid=portal.owner()
    st.markdown(STYLE+cover(),unsafe_allow_html=True)
    labels=[t('Визуализациялар','Визуализации','Visualizations'),t('Талдаулар','Анализы','Analyses')]
    if uid:
        labels.extend([t('Сурет жариялау','Опубликовать изображение','Share image'),t('Талдау жариялау','Опубликовать анализ','Share analysis')])
    i=st.session_state.get('cg_section',0)
    if i not in range(len(labels)):
        i=0
    with st.container(horizontal=True,key='cg_tabs'):
        for j,label in enumerate(labels):
            icon=('collections','analytics','add_photo_alternate','post_add')[j]
            st.button(label,icon=':material/'+icon+':',key='cg_tab_'+str(j),type='primary' if j==i else 'secondary',on_click=switch,args=(j,))
    if i in (1,3):
        st.caption(t('ЖИ бағалары алдын ала берілген.','Оценки ИИ предварительные.','AI scores are preliminary.'))
    try:
        if i<2:
            feed(uid,i==0)
        else:
            manage(uid,i==2)
    except Exception:
        st.error(t('Галерея сұранысы орындалмады.','Не удалось выполнить запрос галереи.','Gallery request failed.'))
