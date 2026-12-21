"""Server-side Streamlit gallery. Only explicitly shared content is displayed."""
import base64
import streamlit as st
import portal

V='urban_v6_visuals'
A='urban_public_analyses'
H='urban_history'
VOTES='urban_analysis_votes'
COUNTS='urban_analysis_counts'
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
        st.info(t('Әзірге талдау жоқ.','Пока нет анализов.','No analyses yet.'))
    return rows[:6]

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

import io
from PIL import Image, ImageOps

FIELDS='id,title,summary,scores,created_at,author_name,before_b64,after_b64'
EXTRA="""<style>
.paircg{display:grid;grid-template-columns:1fr 1fr;gap:4px;overflow:hidden;border-radius:14px;margin:4px 0}
.paircg div{position:relative;min-width:0}
.paircg img{display:block;width:100%;aspect-ratio:1.15;object-fit:cover;border-radius:0!important}
.paircg b{position:absolute;bottom:9px;left:8px;background:#40101fe0;color:white!important;border-radius:20px;padding:5px 10px;font:600 12px Arial}
.cgby{display:flex;gap:10px;align-items:center;font-size:14px;margin:7px 0;overflow-wrap:anywhere}
.cgby b{background:#641d32;color:white!important;display:grid;place-items:center;border-radius:50%;width:32px;height:32px;flex:none}
.cgby time{margin-left:auto;opacity:.72}
.cgmeter{display:flex;justify-content:space-between;font-size:14px;margin:12px 0 5px}
.cgtrack{background:#b98c6536;height:6px;border-radius:6px;overflow:hidden}
.cgtrack div{height:100%;background:#a45163;border-radius:6px}
@media(max-width:520px){.paircg b{font-size:11px;padding:4px 6px;left:4px}.cgby{flex-wrap:wrap}}
</style>"""

def encode(raw):
    if len(raw)>10*1024**2:
        raise ValueError
    with Image.open(io.BytesIO(raw)) as im:
        if im.format not in ('PNG','JPEG','WEBP') or im.width*im.height>24000000:
            raise ValueError
        im=ImageOps.exif_transpose(im).convert('RGB')
        im.thumbnail((1280,1280))
        out=io.BytesIO()
        im.save(out,'JPEG',quality=82,optimize=True)
        data=base64.b64encode(out.getvalue()).decode()
        if len(data)>1500000:
            raise ValueError
        return data

def labels():
    return t('Дейін','До','Before'),t('Кейін · жоба','После · проект','After · proposal')

def compare(before,after):
    if not (before and after):
        st.caption(t('Автор суреттерді әлі қоспады.','Автор ещё не добавил фото.','Photos not yet added.'))
        return
    html=''
    for data,label in zip((before,after),labels()):
        html+=f'<div><img alt="{label}" src="data:image/jpeg;base64,{escape(data)}"><b>{label}</b></div>'
    st.markdown('<div class="paircg">'+html+'</div>',unsafe_allow_html=True)
    with st.expander(t('Толық суреттер','Фото целиком','Full images')):
        for data,label in zip((before,after),labels()):
            st.image(base64.b64decode(data),caption=label,use_container_width=True)

def show_scores(values):
    names=[t('Көгалдандыру','Озеленение','Greenery'),t('Қолжетімділік','Доступность','Access'),
           t('Жайлылық','Комфорт','Comfort'),t('Қауіпсіздік','Безопасность','Safety')]
    html=''
    for k,name in zip(KEYS,names):
        n=values.get(k)
        valid=type(n) in (float,int) and 0<=n<=100
        s=str(n)+'/100' if valid else '—'
        html+=f'<div class="cgmeter">{name}<b>{s}</b></div><div class="cgtrack"><div style="width:{n if valid else 0}%"></div></div>'
    st.markdown(html,unsafe_allow_html=True)

def change_vote(rid,uid,old,new):
    if not uid or uid!=portal.owner() or new not in (-1,1):
        return
    where={'owner_id':'eq.'+uid,'analysis_id':'eq.'+rid}
    if old==new:
        portal.db('DELETE',VOTES,where)
    elif old:
        portal.db('PATCH',VOTES,where,{'vote':new})
    else:
        portal.db('POST',VOTES,payload={'owner_id':uid,'analysis_id':rid,'vote':new})

def reactions(rows,uid):
    ids='in.('+','.join(r['id'] for r in rows)+')'
    totals={r['analysis_id']:r for r in get(COUNTS,'analysis_id,likes,dislikes',analysis_id=ids)}
    mine={r['analysis_id']:r['vote'] for r in get(VOTES,'analysis_id,vote',analysis_id=ids,owner_id='eq.'+uid)} if uid else {}
    return totals,mine

def feed(uid):
    rows=page(A,FIELDS,'feed',uid)
    if not rows:
        return
    try:
        totals,mine=reactions(rows,uid)
    except Exception:
        totals=None
        st.warning(t('Дауыс беру қолжетімсіз.','Голосование недоступно.','Voting unavailable.'))
    cols=st.columns(2)
    for i,r in enumerate(rows):
        rid=r['id']
        with cols[i%2],st.container(key='cgcard_'+rid,border=True):
            name=r.get('author_name') or t('Автор көрсетілмеген','Автор не указан','Author not listed')
            st.markdown(f'<div class="cgname">{escape(r["title"])}</div><div class="cgby"><b>{escape(name[:1].upper())}</b>{escape(name)}<time>{escape(r["created_at"][:10])}</time></div>',unsafe_allow_html=True)
            compare(r.get('before_b64'),r.get('after_b64'))
            st.text(r['summary'])
            show_scores(r['scores'])
            if totals is not None:
                with st.container(horizontal=True):
                    for v,field,icon,label in [(1,'likes','thumb_up',t('Ұнайды','Нравится','Like')),(-1,'dislikes','thumb_down',t('Ұнамайды','Не нравится','Dislike'))]:
                        old=mine.get(rid)
                        if st.button(label+' · '+str(totals.get(rid,{}).get(field,0)),icon=':material/'+icon+':',type='primary' if v==old else 'secondary',key='vote_'+rid+field,disabled=not uid):
                            change_vote(rid,uid,old,v)
                            st.rerun()

def manage(uid):
    if not uid:
        return
    owner='eq.'+uid
    rows=page(H,'id,created_at,result','edit',uid,owner_id=owner)
    if not rows:
        return
    byid={r['id']:r for r in rows}
    titles={r['id']:r['title'] for r in get(A,'id,title',owner_id=owner,id='in.('+','.join(byid)+')')}
    rid=st.selectbox(t('Тарихтан талдауды таңдаңыз','Выберите анализ из истории','Choose a saved analysis'),list(byid),
        format_func=lambda x:byid[x]['created_at'][:16].replace('T',' ')+' UTC · '+titles.get(x,str(byid[x]['result'].get('description',''))[:65]))
    cond={'owner_id':owner,'id':'eq.'+rid}
    saved=get(A,FIELDS,**cond)
    r=saved[0] if saved else {}
    result=byid[rid]['result']
    key='pub2_'+uid+rid+str(bool(saved))
    with st.expander(t('Жеке талдау','Личный анализ','Private analysis')):
        st.text(result.get('description',''))
        for item in result.get('recommendations') or []:
            st.text('• '+str(item))
    if saved:
        if st.button(t('Галереядан алып тастау','Снять с публикации','Unpublish'),key=key+'del'):
            portal.db('DELETE',A,cond)
            st.rerun()
    profile=str(st.user.get('name') or '').strip()
    author=st.text_input(t('Автордың ашық аты','Публичное имя автора','Public author name'),value=r.get('author_name') or (profile[:60] if '@' not in profile else ''),max_chars=60,key=key+'name').strip()
    title=st.text_input(t('Атауы','Название','Title'),value=r.get('title',''),max_chars=100,key=key+'title').strip()
    summary=st.text_area(t('Қысқаша талдау және ұсыныстар','Краткий анализ и рекомендации','Summary and recommendations'),value=r.get('summary',''),max_chars=900,key=key+'summary').strip()
    before,after=r.get('before_b64'),r.get('after_b64')
    st.caption(t('JPG, PNG, WEBP · әр сурет 10 МБ дейін','JPG, PNG, WEBP · до 10 МБ на фото','JPG, PNG, WEBP · up to 10 MB each'))
    types=['jpg','jpeg','png','webp']
    f=st.file_uploader(labels()[0],type=types,key=key+'original')
    g=st.file_uploader(labels()[1],type=types,key=key+'after')
    raw=None
    if not g and st.checkbox(t('Сақталған визуализациядан таңдау','Выбрать из сохранённых визуализаций','Choose a saved visualization'),key=key+'choose'):
        visuals=get(V,'id,title',owner_id=owner,order='created_at.desc',limit=100)
        options={v['id']:v['title'] for v in visuals}
        if options:
            vid=st.selectbox(t('Жоба суреті','Изображение проекта','Design image'),list(options),format_func=options.get,key=key+'vid')
            raw=base64.b64decode(get(V,'image_b64',id='eq.'+vid,owner_id=owner)[0]['image_b64'])
        else:
            st.info(t('Сақталған сурет жоқ.','Нет сохранённых изображений.','No saved images.'))
    try:
        if f: before=encode(f.getvalue())
        if g or raw: after=encode(g.getvalue() if g else raw)
    except Exception:
        st.warning(t('Суретті кішірейтіп, қайта жүктеңіз.','Уменьшите фото и загрузите снова.','Resize the image and retry.'))
        return
    compare(before,after)
    values=r.get('scores',scores(result))
    show_scores(values)
    ok=st.checkbox(t('Атымды, мәтінді, бағаларды және екі суретті жариялауға келісемін. Жеке деректер мен мекенжайды алып тастадым.',
        'Разрешаю публиковать имя, текст, оценки и оба изображения. Адрес и личные данные удалены.',
        'I agree to share my name, text, scores and both images. I removed addresses and personal details.'),key=key+'consent')
    label=t('Өзгерістерді сақтау','Сохранить изменения','Save changes') if saved else t('Жариялау','Опубликовать','Publish')
    if st.button(label,type='primary',key=key+'submit'):
        if not (ok and title and author and summary and before and after) or '@' in author:
            st.warning(t('Аты-жөніңізді не лақап атыңызды (email емес), мәтінді, екі суретті және келісімді тексеріңіз.',
            'Проверьте имя (не email), текст, оба фото и согласие.','Check name (no email), text, both images and consent.'))
            return
        payload=dict(author_name=author,title=title,summary=summary,before_b64=before,after_b64=after)
        if saved:
            portal.db('PATCH',A,cond,payload)
        else:
            portal.db('POST',A,payload=dict(payload,id=rid,owner_id=uid,scores=values))
        st.session_state['ag_edit']=False
        st.session_state['ag_saved']=True
        st.session_state['cg_p_feed_'+uid]=0
        st.rerun()

def render_gallery():
    uid=portal.owner()
    st.markdown(STYLE+EXTRA+cover(),unsafe_allow_html=True)
    edit=bool(uid and st.session_state.get('ag_edit'))
    with st.container(horizontal=True,key='cg_tabs'):
        for mode,icon,label in [(False,'analytics',t('Талдаулар','Анализы','Analyses')),(True,'post_add',t('Талдау жариялау','Опубликовать анализ','Publish analysis'))]:
            if mode and not uid: continue
            if st.button(label,icon=':material/'+icon+':',type='primary' if mode==edit else 'secondary',key='ag_btn_'+str(mode)):
                st.session_state['ag_edit']=mode
                st.rerun()
    if st.session_state.pop('ag_saved',False):
        st.success(t('Талдау сақталды.','Анализ сохранён.','Analysis saved.'))
    st.caption(t('ЖИ бағалары алдын ала берілген. «Кейін» суреті — жобалық ұсыныс.',
                 'Оценки ИИ предварительные. «После» показывает проектное предложение.',
                 'AI scores are preliminary. After shows the proposed design.'))
    if not uid:
        st.caption(t('Жариялау және дауыс беру үшін аккаунтқа кіріңіз.','Войдите для публикации и голосования.','Sign in to publish and vote.'))
    try:
        manage(uid) if edit else feed(uid)
    except Exception:
        st.error(t('Деректерді өңдеу мүмкін болмады.','Не удалось обработать данные.','Could not process gallery data.'))
