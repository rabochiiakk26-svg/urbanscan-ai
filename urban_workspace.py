"""UrbanScan AI v6: authenticated workspace, public opt-in gallery, browser comparison."""
import base64, io, uuid, json, logging
from urllib.parse import urlparse
from html import escape
import requests
import streamlit as st
import streamlit.components.v1 as components
from PIL import Image, ImageOps
import portal
from account_cards import account_cards

TABLES = {'profiles','projects','notes','images','likes'}
LABELS = {
 'materials':('Материалдар','Материалы','Materials'), 'gallery':('Галерея','Галерея','Gallery'),
 'projects':('Менің жобаларым','Мои проекты','My projects'), 'images':('Менің визуализацияларым','Мои визуализации','My visualizations'),
 'achievements':('Жетістіктерім','Достижения','Achievements'), 'notes':('Жеке блокнот','Личный блокнот','Notebook'),
 'profession':('Мамандығы','Специальность','Profession'), 'city':('Қала','Город','City'), 'institution':('Жұмыс / университет','Работа / университет','Work / university'),
 'save':('Сақтау','Сохранить','Save'), 'saved':('Сақталды','Сохранено','Saved'), 'title':('Атауы','Название','Title'),
 'desc':('Сипаттама','Описание','Description'), 'add':('Қосу','Добавить','Add'), 'delete':('Өшіру','Удалить','Delete'),
 'confirm':('Өшіруді растаймын','Подтверждаю удаление','Confirm deletion'), 'empty':('Әзірге бос','Пока пусто','Nothing yet'),
 'draft':('Эскиз','Черновик','Draft'), 'active':('Жұмыс барысында','В работе','In progress'), 'done':('Аяқталды','Завершено','Complete'),
 'status':('Күйі','Статус','Status'), 'no_project':('Жоба таңдалмаған','Без проекта','No project'), 'project':('Жоба','Проект','Project'),
 'publish':('Галереяға жариялау','Опубликовать в галерее','Publish to gallery'), 'unpublish':('Жариялауды тоқтату','Снять с публикации','Unpublish'),
 'consent':('Бұл суретті жариялауға құқығым бар, жеке деректер жоқ','У меня есть право публиковать изображение, личных данных нет','I have permission to publish and there is no personal data'),
 'public_note':('Тек жарияланған ЖИ концепциялары көрсетіледі. Бастапқы фотолар жеке қалады.','Здесь только опубликованные ИИ-концепции. Исходные фотографии остаются закрытыми.','Only published AI concepts appear here. Original photos stay private.'),
 'private_note':('Суреттер әдепкіде жеке сақталады.','По умолчанию изображения приватные.','Images are private by default.'),
 'save_image':('Менің визуализацияларыма сақтау','Сохранить в мои визуализации','Save to my visualizations'),
 'like':('Ұнату','Нравится','Like'), 'unlike':('Ұнатуды алып тастау','Убрать лайк','Unlike'), 'download':('Жүктеу','Скачать','Download'),
 'search':('Іздеу','Поиск','Search'), 'all':('Барлығы','Все','All'), 'theme':('Режим','Режим','Theme'),
 'light':('Жарық','Светлый','Light'), 'dark':('Қараңғы','Тёмный','Dark'), 'menu':('Мәзір','Меню','Menu'),
 'db':('Деректер қорына қосылу мүмкін болмады. SQL жаңартуын тексеріңіз.','Не удалось обратиться к базе. Проверьте SQL-обновление.','Database unavailable. Check the SQL migration.'),
 'first':('Алғашқы жоба','Первый проект','First project'), 'designer':('AI Designer','AI Designer','AI Designer'),
 'explorer':('Urban Explorer','Urban Explorer','Urban Explorer'), 'author':('Urban Author','Urban Author','Urban Author'),
 'writer':('Idea Keeper','Idea Keeper','Idea Keeper'), 'expert':('Urban Expert','Urban Expert','Urban Expert'),
 'locked':('Әлі ашылмаған','Пока закрыто','Locked'), 'earned':('Ашылды','Получено','Unlocked'),
 'limit':('Соңғы 30 жазба көрсетіледі.','Показаны последние 30 записей.','Showing the latest 30 entries.'),
}
def tr(k):
    return LABELS[k][{'KZ':0,'RU':1,'EN':2}.get(st.session_state.get('lang'),0)]

def uid():
    owner=portal.owner()
    if not owner: raise ValueError('Authentication required')
    return owner

def db(method,table,params=None,payload=None):
    if table not in TABLES: raise ValueError('Unknown table')
    url=str(portal.secret('SUPABASE_URL')).strip().rstrip('/')
    if url.endswith('/rest/v1'): url=url[:-8]
    u=urlparse(url); key=str(portal.secret('SUPABASE_SECRET_KEY')).strip()
    if u.scheme!='https' or not u.hostname or not u.hostname.endswith('.supabase.co') or u.username or u.password or u.port or u.path or u.query or u.fragment or not key or key.startswith('sb_publishable_'):
        raise ValueError('Invalid database config')
    headers={'apikey':key,'Content-Type':'application/json','Prefer':'return=minimal'}
    if not key.startswith('sb_secret_'): headers['Authorization']='Bearer '+key
    try:
        r=requests.request(method,url+'/rest/v1/urban_v6_'+table,params=params,json=payload,headers=headers,timeout=15,allow_redirects=False)
        if not 200<=r.status_code<300:
            logging.getLogger('urbanscan.v6').error('URBAN_V6 %s %s HTTP %s',method,table,r.status_code)
            raise ValueError('Database request failed')
        return r.json() if r.content else None
    except requests.RequestException:
        raise ValueError('Database unavailable') from None

def own_rows(table,select='*',limit=30,**extra):
    return db('GET',table,dict(select=select,owner_id='eq.'+uid(),limit=limit,**extra)) or []

def own_filter(rowid): return {'id':'eq.'+str(rowid),'owner_id':'eq.'+uid()}

def create(table,**fields):
    db('POST',table,payload=dict(fields,id=str(uuid.uuid4()),owner_id=uid()))

def render_profile():
    try:
        owner=uid(); rows=own_rows('profiles',limit=1); row=rows[0] if rows else {}
        with st.form('v6_profile'):
            fields={k:st.text_input(tr(k),value=row.get(k,''),max_chars=180 if k=='institution' else 120) for k in ('profession','city','institution')}
            if st.form_submit_button(tr('save')):
                if rows: db('PATCH','profiles',{'owner_id':'eq.'+owner},fields)
                else: db('POST','profiles',payload=dict(fields,owner_id=owner))
                st.success(tr('saved'))
    except Exception: st.error(tr('db'))

def remove_control(table,rowid):
    if st.checkbox(tr('confirm'),key=f'v6_confirm_{table}_{rowid}'):
        if st.button(tr('delete'),key=f'v6_del_{table}_{rowid}'):
            if table=='projects': db('PATCH','images',{'owner_id':'eq.'+uid(),'project_id':'eq.'+rowid},{'project_id':None})
            db('DELETE',table,own_filter(rowid)); st.rerun()

def render_projects():
    try:
        st.subheader(tr('projects'))
        with st.form('v6_new_project',clear_on_submit=True):
            title=st.text_input(tr('title'),max_chars=120); desc=st.text_area(tr('desc'),max_chars=4000)
            if st.form_submit_button(tr('add')) and title.strip(): create('projects',title=title.strip(),description=desc); st.rerun()
        rows=own_rows('projects',order='created_at.desc'); st.caption(tr('limit'))
        if not rows: st.info(tr('empty'))
        for row in rows:
            rid=row['id']
            with st.expander(row['title']):
                with st.form('v6_edit_project_'+rid):
                    title=st.text_input(tr('title'),row['title'],max_chars=120); desc=st.text_area(tr('desc'),row['description'],max_chars=4000)
                    statuses=['draft','active','done']; status=st.selectbox(tr('status'),statuses,index=statuses.index(row['status']),format_func=tr)
                    if st.form_submit_button(tr('save')) and title.strip():
                        db('PATCH','projects',own_filter(rid),dict(title=title.strip(),description=desc,status=status)); st.rerun()
                linked=own_rows('images','id,title',project_id='eq.'+rid)
                for image in linked: st.text(image['title'])
                remove_control('projects',rid)
    except Exception: st.error(tr('db'))

def render_notes():
    try:
        st.subheader(tr('notes'))
        with st.form('v6_new_note',clear_on_submit=True):
            title=st.text_input(tr('title'),max_chars=120); body=st.text_area(tr('desc'),max_chars=12000)
            if st.form_submit_button(tr('add')) and title.strip(): create('notes',title=title.strip(),body=body); st.rerun()
        rows=own_rows('notes',order='created_at.desc'); st.caption(tr('limit'))
        if not rows: st.info(tr('empty'))
        for row in rows:
            rid=row['id']
            with st.expander(row['title']):
                with st.form('v6_edit_note_'+rid):
                    title=st.text_input(tr('title'),row['title'],max_chars=120); body=st.text_area(tr('desc'),row['body'],max_chars=12000)
                    if st.form_submit_button(tr('save')) and title.strip(): db('PATCH','notes',own_filter(rid),dict(title=title.strip(),body=body)); st.rerun()
                remove_control('notes',rid)
    except Exception: st.error(tr('db'))

def jpeg(raw,max_side=1200,cap=375000):
    with Image.open(io.BytesIO(raw)) as im:
        if im.width*im.height>30_000_000: raise ValueError('Image too large')
        im=ImageOps.exif_transpose(im).convert('RGB'); im.thumbnail((max_side,max_side))
        for q in (85,70,55,40):
            out=io.BytesIO(); im.save(out,'JPEG',quality=q,optimize=True)
            if len(out.getvalue())<=cap: return out.getvalue()
    raise ValueError('Image too large')

def save_visualization(raw,identity):
    if not portal.owner(): return
    try:
        owner=uid(); projects=own_rows('projects','id,title',order='created_at.desc')
        project_names={p['id']:p['title'] for p in projects}; choices=[None]+list(project_names)
        st.caption(tr('private_note'))
        with st.form('v6_save_image_'+identity[:16]):
            title=st.text_input(tr('title'),value='UrbanScan AI',max_chars=120)
            project=st.selectbox(tr('project'),choices,format_func=lambda p:project_names.get(p,tr('no_project')))
            if st.form_submit_button(tr('save_image')) and title.strip():
                if owner!=uid(): raise ValueError('Owner changed')
                create('images',title=title.strip(),image_b64=base64.b64encode(jpeg(raw)).decode('ascii'),project_id=project)
                st.success(tr('saved'))
    except Exception: st.error(tr('db'))

def image_data(row): return base64.b64decode(row['image_b64'],validate=True)

def render_images():
    try:
        st.subheader(tr('images')); st.caption(tr('private_note')); st.caption(tr('limit'))
        rows=own_rows('images',order='created_at.desc')
        projects=own_rows('projects','id,title',order='created_at.desc'); names={p['id']:p['title'] for p in projects}; choices=[None]+list(names)
        if not rows: st.info(tr('empty'))
        for row in rows:
            rid=row['id']
            with st.container(border=True):
                st.text(row['title']); raw=image_data(row); st.image(raw,width=480)
                st.download_button(tr('download'),raw,file_name='UrbanScan_concept.jpg',mime='image/jpeg',key='v6_img_dl_'+rid)
                with st.form('v6_image_edit_'+rid):
                    title=st.text_input(tr('title'),row['title'],max_chars=120)
                    project=st.selectbox(tr('project'),choices,index=choices.index(row['project_id']) if row['project_id'] in choices else 0,format_func=lambda p:names.get(p,tr('no_project')))
                    if st.form_submit_button(tr('save')) and title.strip(): db('PATCH','images',own_filter(rid),dict(title=title.strip(),project_id=project)); st.rerun()
                if row['public']:
                    if st.button(tr('unpublish'),key='v6_unpub_'+rid): db('PATCH','images',own_filter(rid),{'public':False}); st.rerun()
                else:
                    if st.checkbox(tr('consent'),key='v6_consent_'+rid):
                        if st.button(tr('publish'),key='v6_pub_'+rid): db('PATCH','images',own_filter(rid),{'public':True}); st.rerun()
                remove_control('images',rid)
    except Exception: st.error(tr('db'))

def render_gallery():
    st.title(tr('gallery')); st.caption(tr('public_note')); st.caption(tr('limit'))
    try:
        rows=db('GET','images',{'public':'eq.true','select':'id,title,image_b64,created_at','order':'created_at.desc','limit':30}) or []
        if not rows: st.info(tr('empty'))
        owner=portal.owner(); cols=st.columns(3)
        for i,row in enumerate(rows):
            rid=row['id']; likes=db('GET','likes',{'image_id':'eq.'+rid,'select':'owner_id','limit':1000}) or []
            liked=bool(owner and any(r['owner_id']==owner for r in likes))
            with cols[i%3]:
                with st.container(border=True):
                    st.image(image_data(row),use_container_width=True); st.text(row['title']); st.caption('AI · '+row['created_at'][:10])
                    if st.button(('♥ ' if liked else '♡ ')+str(len(likes))+('+' if len(likes)==1000 else '')+' · '+tr('unlike' if liked else 'like'),key='v6_like_'+rid,disabled=not owner):
                        current=uid()
                        visible=db('GET','images',{'id':'eq.'+rid,'public':'eq.true','select':'id','limit':1}) or []
                        if visible:
                            if liked: db('DELETE','likes',{'image_id':'eq.'+rid,'owner_id':'eq.'+current})
                            else: db('POST','likes',payload={'image_id':rid,'owner_id':current})
                        st.rerun()
    except Exception: st.error(tr('db'))

def render_achievements():
    try:
        owner=uid(); counts={k:len(own_rows(k,'id',limit=100)) for k in ('projects','images','notes')}
        history=portal.db('GET','urban_history',{'owner_id':'eq.'+owner,'select':'id','limit':100}) or []
        public=len(own_rows('images','id',limit=100,public='eq.true'))
        badges=[('first',counts['projects'],1,'🏛️'),('designer',counts['images'],5,'✦'),('explorer',len(history),1,'⌖'),('author',public,1,'♡'),('writer',counts['notes'],3,'✎'),('expert',len(history),10,'★')]
        st.subheader(tr('achievements')); cols=st.columns(3)
        for i,(key,n,target,icon) in enumerate(badges):
            with cols[i%3]:
                with st.container(border=True):
                    st.subheader(icon+' '+tr(key)); st.progress(min(n/target,1.0)); st.caption(f'{min(n,target)}/{target} · '+tr('earned' if n>=target else 'locked'))
    except Exception: st.error(tr('db'))

def compare_live(before,after,before_label,after_label):
    with Image.open(io.BytesIO(before)) as src:
        size=ImageOps.exif_transpose(src).size
    ratio=size[0]/size[1]; height=max(240,min(650,round(850/ratio)))
    def data(raw): return base64.b64encode(jpeg(raw,max_side=1500,cap=600000)).decode('ascii')
    a,b=data(before),data(after)
    html='''<!doctype html><html><meta name="viewport" content="width=device-width,initial-scale=1"><style>
    *{box-sizing:border-box}body{margin:0;font:14px system-ui;color:white}.frame{position:relative;width:100%;height:HEIGHTpx;overflow:hidden;border-radius:14px;background:#40101f;touch-action:pan-y;--pos:50%}img{position:absolute;inset:0;width:100%;height:100%;object-fit:contain;pointer-events:none}.before{clip-path:inset(0 calc(100% - var(--pos)) 0 0);background:#40101f}.line{position:absolute;top:0;bottom:0;left:var(--pos);width:3px;background:white;transform:translateX(-50%);pointer-events:none}.knob{position:absolute;left:var(--pos);top:50%;transform:translate(-50%,-50%);background:#641d32;border:2px solid white;border-radius:50%;padding:12px;pointer-events:none;box-shadow:0 2px 12px #0005}.label{position:absolute;top:12px;padding:7px 10px;background:#40101fdd;border-radius:6px;pointer-events:none}.l{left:12px}.r{right:12px}input{position:absolute;inset:0;width:100%;height:100%;margin:0;opacity:0;cursor:ew-resize;touch-action:none}.frame:focus-within{outline:2px solid #b98c65;outline-offset:-2px}</style><div class="frame" id="frame"><img src="data:image/jpeg;base64,AFTER"><img class="before" src="data:image/jpeg;base64,BEFORE"><div class="line"></div><div class="knob">◀ ▶</div><span class="label l">BL</span><span class="label r">AL</span><input id="slider" type="range" min="0" max="100" value="50" aria-label="Before after comparison"></div><script>const f=document.getElementById('frame'),s=document.getElementById('slider');s.addEventListener('input',()=>f.style.setProperty('--pos',s.value+'%'));let drag=false;function move(e){const r=f.getBoundingClientRect();s.value=Math.max(0,Math.min(100,(e.clientX-r.left)/r.width*100));f.style.setProperty('--pos',s.value+'%')}s.addEventListener('pointerdown',e=>{drag=true;s.setPointerCapture(e.pointerId);move(e)});s.addEventListener('pointermove',e=>{if(drag)move(e)});s.addEventListener('pointerup',()=>drag=false);s.addEventListener('pointercancel',()=>drag=false);</script></html>'''
    html=html.replace('HEIGHT',str(height)).replace('data:image/jpeg;base64,AFTER','data:image/jpeg;base64,'+b).replace('data:image/jpeg;base64,BEFORE','data:image/jpeg;base64,'+a).replace('>BL<','>'+escape(before_label)+'<').replace('>AL<','>'+escape(after_label)+'<')
    components.html(html,height=height+4,scrolling=False)
from materials_library import render_materials
from notes_board import render_notes
from my_projects import render_projects, render_achievements
