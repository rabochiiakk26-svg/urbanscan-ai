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
        st.info(t('Бұл бөлімде әзірге жұмыс жоқ.','В этом разделе пока нет работ.','No items in this section yet.'))
    return rows[:6]

def feed(uid,visual):
    rows=(page(V,'id,title,image_b64,created_at','v',uid,published='eq.true') if visual else
          page(A,'id,title,summary,scores,created_at','a',uid))
    if not rows:
        return
    data=likes(rows,uid) if visual else None
    cols=st.columns(2)
    for i,r in enumerate(rows):
        with cols[i%2],st.container(border=True):
            if visual:
                photo(r)
            st.text(r['title'])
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

def render_gallery():
    st.title(t('Қоғамдық галерея','Общая галерея','Community gallery'))
    st.caption(t('Авторлар өздері жариялаған жұмыстар. ЖИ бағалары алдын ала берілген.',
        'Работы опубликованы авторами. Оценки ИИ предварительные.','Works shared by their authors. AI scores are preliminary.'))
    uid=portal.owner()
    labels=[t('Визуализациялар','Визуализации','Visualizations'),t('Талдаулар','Анализы','Analyses')]
    if uid:
        labels.extend([t('Сурет жариялау','Мои изображения','My images'),t('Талдау жариялау','Мои анализы','My analyses')])
    else:
        st.caption(t('Жариялау немесе лайк басу үшін аккаунтқа кіріңіз.','Войдите, чтобы публиковать и ставить лайки.','Sign in to publish or like.'))
    choice=st.radio(t('Бөлім','Раздел','Section'),labels,horizontal=True,key='cg_menu_'+str(uid),label_visibility='collapsed')
    i=labels.index(choice)
    try:
        if i<2:
            feed(uid,i==0)
        else:
            manage(uid,i==2)
    except Exception:
        st.error(t('Галерея сұранысы орындалмады.','Не удалось выполнить запрос галереи.','Gallery request failed.'))

