"""UrbanScan v6: authenticated private workspace and opt-in gallery."""
import base64
import io
import uuid
import streamlit as st
from PIL import Image, ImageOps
import portal


def L(k,r,e):
    return (k,r,e)[{'KZ':0,'RU':1,'EN':2}.get(st.session_state.get('lang'),0)]


def own(table, select='*', order=None, limit=100):
    uid=portal.owner()
    if not uid: raise ValueError('Sign-in required')
    q={'owner_id':'eq.'+uid,'select':select,'limit':limit}
    if order: q['order']=order
    return portal.db('GET',table,q) or []


def insert(table,data):
    uid=portal.owner()
    if not uid: raise ValueError('Sign-in required')
    portal.db('POST',table,payload={**data,'owner_id':uid})


def modify(table,id,data=None):
    uid=portal.owner()
    if not uid: raise ValueError('Sign-in required')
    portal.db('PATCH' if data is not None else 'DELETE',table,{'owner_id':'eq.'+uid,'id':'eq.'+str(id)},data)


def profile():
    return next(iter(own('urban_v6_profiles',limit=1)),{})


def update_profile(data):
    uid=portal.owner()
    if not uid: raise ValueError('Sign-in required')
    if profile(): portal.db('PATCH','urban_v6_profiles',{'owner_id':'eq.'+uid},data)
    else: insert('urban_v6_profiles',data)


def get_theme():
    uid=portal.owner()
    if st.session_state.get('future_theme_owner','uninitialized')!=uid:
        st.session_state.future_theme_owner=uid
        st.session_state.future_theme_mode='light'
        if uid:
            try: st.session_state.future_theme_mode=profile().get('theme','light')
            except Exception: pass
    return st.session_state.get('future_theme_mode','light')


def toggle_theme():
    mode='light' if get_theme()=='dark' else 'dark'
    st.session_state.future_theme_mode=mode
    if portal.owner():
        try: update_profile({'theme':mode})
        except Exception: st.session_state.future_theme_warning=True


def error():
    st.error(L('Сақтау немесе деректерді жүктеу мүмкін болмады. Supabase пен future.sql кодын тексеріңіз.','Не удалось сохранить или загрузить данные. Проверьте Supabase и future.sql.','Could not save or load data. Check Supabase and future.sql.'))


def save_label(): return L('Сақтау','Сохранить','Save')
def delete_label(): return L('Өшіру','Удалить','Delete')
def title_label(): return L('Атауы','Название','Title')


def jpeg(raw):
    with Image.open(io.BytesIO(raw)) as im:
        im=ImageOps.exif_transpose(im).convert('RGB')
        im.thumbnail((1280,1280))
        out=io.BytesIO(); im.save(out,format='JPEG',quality=84,optimize=True)
    data=base64.b64encode(out.getvalue()).decode('ascii')
    if len(data)>1500000: raise ValueError('Image too large')
    return data


def save_visualization(raw,identity):
    if not portal.owner(): return
    key='v6_save_'+identity[:20]
    st.subheader(L('Менің визуализацияларым','Мои визуализации','My visualizations'))
    with st.form(key):
        name=st.text_input(title_label(),max_chars=120)
        submitted=st.form_submit_button(save_label())
    if submitted:
        if not name.strip(): st.warning(L('Атау енгізіңіз','Введите название','Enter a title'));return
        try:
            insert('urban_v6_visuals',{'id':str(uuid.uuid4()),'title':name.strip(),'image_b64':jpeg(raw),'published':False})
            st.success(L('Жеке галереяға сақталды','Сохранено в личной галерее','Saved privately'))
        except Exception: error()


def render_profile():
    row=profile()
    with st.form('v6_profile'):
        profession=st.text_input(L('Мамандығы','Профессия','Profession'),row.get('profession',''),max_chars=120)
        city=st.text_input(L('Қаласы','Город','City'),row.get('city',''),max_chars=120)
        org=st.text_input(L('Жұмысы / университеті','Работа / университет','Work / university'),row.get('organization',''),max_chars=160)
        if st.form_submit_button(save_label()):
            update_profile({'profession':profession.strip(),'city':city.strip(),'organization':org.strip()})
            st.success(L('Профиль сақталды','Профиль сохранён','Profile saved'))
    st.caption(L('Бұл ақпарат жеке сақталады. Аватарды бұрынғы профиль бөлімінде өзгертіңіз.','Данные остаются приватными. Аватар можно изменить в прежнем профиле.','These details are private. Change your avatar in the original profile.'))


def render_notes():
    with st.form('v6_new_note',clear_on_submit=True):
        name=st.text_input(title_label(),max_chars=120)
        body=st.text_area(L('Идеялар мен жазбалар','Идеи и заметки','Ideas and notes'),max_chars=10000)
        if st.form_submit_button(L('Жазба қосу','Добавить заметку','Add note')):
            if name.strip(): insert('urban_v6_notes',{'id':str(uuid.uuid4()),'title':name.strip(),'body':body})
            else: st.warning(L('Атау енгізіңіз','Введите название','Enter a title'))
    for row in own('urban_v6_notes',order='created_at.desc'):
        rid=row['id']
        with st.expander(row['title']):
            with st.form('note_'+rid):
                name=st.text_input(title_label(),row['title'],max_chars=120)
                body=st.text_area(L('Жазба','Заметка','Note'),row['body'],max_chars=10000)
                if st.form_submit_button(save_label()) and name.strip():
                    modify('urban_v6_notes',rid,{'title':name.strip(),'body':body});st.rerun()
            if st.button(delete_label(),key='del_note_'+rid): modify('urban_v6_notes',rid);st.rerun()


def render_projects(current_input):
    import urban_pages
    visuals=own('urban_v6_visuals','id,title',order='created_at.desc')
    names={v['id']:v['title'] for v in visuals}
    options=[None]+list(names)
    label=lambda x: names.get(x,L('Таңдалмаған','Не выбрано','None'))
    with st.form('v6_new_project',clear_on_submit=True):
        title=st.text_input(title_label(),max_chars=120)
        desc=st.text_area(L('Сипаттама','Описание','Description'),max_chars=4000)
        attach=st.checkbox(L('Ағымдағы талдауды тіркеу','Прикрепить текущий анализ','Attach current analysis'))
        vid=st.selectbox(L('Сақталған визуализация','Сохранённая визуализация','Saved visualization'),options,format_func=label)
        if st.form_submit_button(L('Жаңа жоба','Создать проект','Create project')):
            result=urban_pages.current_result(current_input) if attach else None
            if not title.strip(): st.warning(L('Атау енгізіңіз','Введите название','Enter a title'))
            elif attach and not result: st.warning(L('Ағымдағы талдау жоқ','Нет текущего анализа','No current analysis'))
            else: insert('urban_v6_projects',{'id':str(uuid.uuid4()),'title':title.strip(),'description':desc,'analysis':result,'visualization_id':vid})
    for row in own('urban_v6_projects',order='created_at.desc'):
        rid=row['id'];vid=row.get('visualization_id'); result=row.get('analysis')
        with st.expander(row['title']):
            st.caption(L('Талдау тіркелген','Анализ прикреплён','Analysis attached') if result else L('Талдау жоқ','Нет анализа','No analysis'))
            if result:
                st.write(result.get('description',''))
                st.json(result,expanded=False)
            if vid in names:
                image=portal.db('GET','urban_v6_visuals',{'id':'eq.'+vid,'owner_id':'eq.'+portal.owner(),'select':'image_b64','limit':1}) or []
                if image: st.image(base64.b64decode(image[0]['image_b64']),use_container_width=True)
            with st.form('project_'+rid):
                name=st.text_input(title_label(),row['title'],max_chars=120)
                desc=st.text_area(L('Сипаттама','Описание','Description'),row['description'],max_chars=4000)
                pick=st.selectbox(L('Визуализация','Визуализация','Visualization'),options,index=options.index(vid) if vid in options else 0,format_func=label)
                attach=st.checkbox(L('Ағымдағы талдаумен жаңарту','Обновить текущим анализом','Update with current analysis'))
                if st.form_submit_button(save_label()) and name.strip():
                    new=urban_pages.current_result(current_input) if attach else result
                    if attach and not new: st.warning(L('Ағымдағы талдау жоқ','Нет текущего анализа','No current analysis'))
                    else: modify('urban_v6_projects',rid,{'title':name.strip(),'description':desc,'visualization_id':pick,'analysis':new});st.rerun()
            if st.button(delete_label(),key='del_proj_'+rid): modify('urban_v6_projects',rid);st.rerun()


def render_visuals():
    rows=own('urban_v6_visuals',order='created_at.desc',limit=24)
    if not rows: st.info(L('Визуализацияны жасағаннан кейін сақтаңыз.','Сохраните изображение после генерации.','Save an image after generating it.'))
    for row in rows:
        rid=row['id']
        with st.container(border=True):
            st.subheader(row['title']);raw=base64.b64decode(row['image_b64']);st.image(raw,use_container_width=True)
            st.download_button(L('Жүктеу','Скачать','Download'),raw,'UrbanScan.jpg','image/jpeg',key='v6_dl_'+rid)
            if row['published']:
                if st.button(L('Жариялауды тоқтату','Снять с публикации','Unpublish'),key='unpub_'+rid): modify('urban_v6_visuals',rid,{'published':False});st.rerun()
            else:
                consent=st.checkbox(L('Суретті көпшілікке жариялауға келісемін; жеке деректер жоқ.','Согласен опубликовать изображение; личных данных нет.','I agree to publish this image; it contains no personal information.'),key='consent_'+rid)
                if st.button(L('Галереяға жариялау','Опубликовать','Publish'),key='pub_'+rid,disabled=not consent): modify('urban_v6_visuals',rid,{'published':True});st.rerun()
            if st.button(delete_label(),key='del_vis_'+rid): modify('urban_v6_visuals',rid);st.rerun()


def render_gallery():
    st.title(L('Қоғамдық галерея','Общая галерея','Community gallery'))
    st.caption(L('Қолданушылар өз еркімен жариялаған ЖИ концепциялары.','ИИ-концепции, добровольно опубликованные пользователями.','AI concepts voluntarily published by users.'))
    try:
        rows=portal.db('GET','urban_v6_visuals',{'published':'eq.true','select':'id,title,image_b64','order':'created_at.desc','limit':24}) or []
        if not rows: st.info(L('Әзірге жарияланған жұмыс жоқ.','Пока нет опубликованных работ.','No published work yet.'));return
        uid=portal.owner();ids='in.('+','.join(r['id'] for r in rows)+')'
        totals=portal.db('GET','urban_v6_like_counts',{'visual_id':ids,'select':'visual_id,total'}) or []
        counts={r['visual_id']:r['total'] for r in totals}
        mine=set()
        if uid: mine={r['visual_id'] for r in portal.db('GET','urban_v6_likes',{'owner_id':'eq.'+uid,'visual_id':ids,'select':'visual_id'}) or []}
        cols=st.columns(2)
        for i,row in enumerate(rows):
            rid=row['id']
            with cols[i%2],st.container(border=True):
                st.image(base64.b64decode(row['image_b64']),use_container_width=True);st.text(row['title'])
                if st.button(('♥ ' if rid in mine else '♡ ')+str(counts.get(rid,0)),key='like_'+rid,disabled=not uid):
                    # Re-check publication before accepting a like.
                    if portal.db('GET','urban_v6_visuals',{'id':'eq.'+rid,'published':'eq.true','select':'id'}):
                        if rid in mine: portal.db('DELETE','urban_v6_likes',{'owner_id':'eq.'+uid,'visual_id':'eq.'+rid})
                        else: insert('urban_v6_likes',{'visual_id':rid})
                    st.rerun()
        if not uid: st.caption(L('Лайк басу үшін аккаунтқа кіріңіз.','Войдите, чтобы поставить лайк.','Sign in to like.'))
    except Exception: error()


def render_achievements():
    # Counts reflect saved records, not API requests. Never generate extra paid calls.
    counts={k:len(own(t,'id',limit=100)) for k,t in [('analysis','urban_history'),('visual','urban_v6_visuals'),('project','urban_v6_projects'),('note','urban_v6_notes')]}
    badges=[('Urban Explorer','analysis',1),('Urban Expert','analysis',10),('AI Designer','visual',1),('Design Master','visual',5),('Project Creator','project',1),('Idea Collector','note',5)]
    labels={'analysis':L('Талдау','Анализы','Analyses'),'visual':L('Визуализация','Визуализации','Visualizations'),'project':L('Жоба','Проекты','Projects'),'note':L('Жазба','Заметки','Notes')}
    cols=st.columns(2)
    for i,(name,k,target) in enumerate(badges):
        n=counts[k]
        with cols[i%2],st.container(border=True):
            st.subheader(('🏆 ' if n>=target else '🔒 ')+name)
            st.progress(min(1.0,n/target));st.caption(f'{labels[k]}: {min(n,target)}/{target}')
    st.caption(L('Жетістіктер сақталған жұмыстар бойынша есептеледі.','Достижения рассчитываются по сохранённым работам.','Achievements are calculated from saved work.'))


def render_account(tr,set_page,current_input):
    import account_chat
    if not portal.owner(): return account_chat.render_account(tr,set_page)
    st.title(L('Жеке жұмыс кеңістігі','Личное рабочее пространство','Personal workspace'))
    if st.session_state.pop('future_theme_warning',False): error()
    choices={'original':L('Аккаунт және тарих','Аккаунт и история','Account & history'),'projects':L('Менің жобаларым','Мои проекты','My projects'),'visuals':L('Менің визуализацияларым','Мои визуализации','My visualizations'),'achievements':L('Жетістіктер','Достижения','Achievements'),'notes':L('Жеке блокнот','Личный блокнот','Notebook'),'profile':L('Профильді өңдеу','Редактировать профиль','Edit profile')}
    selected=st.selectbox(L('Бөлім','Раздел','Section'),list(choices),format_func=choices.get,key='v6_account_section')
    try:
        if selected=='original': account_chat.render_account(tr,set_page)
        elif selected=='projects': render_projects(current_input)
        elif selected=='visuals': render_visuals()
        elif selected=='achievements': render_achievements()
        elif selected=='notes': render_notes()
        elif selected=='profile': render_profile()
    except Exception: error()


MATERIALS=[
 (('Гранит','Гранит','Granite'),('Табиғи тас','Природный камень','Natural stone'),('Төзімді, аязға шыдамды; кедір-бұдыр бетті таңдаңыз.','Долговечен, морозостоек; выбирайте шероховатую поверхность.','Durable, frost-resistant; specify a textured finish.'),('Жаяу жолдар, баспалдақтар','Дорожки, ступени','Paths, steps')),
 (('Бетон брусчатка','Бетонная брусчатка','Concrete pavers'),('Бетон','Бетон','Concrete'),('Жөндеуге ыңғайлы; дұрыс негіз бен дренаж қажет.','Ремонтопригодна; нужны основание и дренаж.','Repairable; requires a suitable base and drainage.'),('Тротуар, алаң','Тротуары, площади','Walkways, plazas')),
 (('Термоағаш','Термодревесина','Thermowood'),('Ағаш','Дерево','Wood'),('Табиғи көрініс; бекіткіштер мен күтім қажет.','Естественная фактура; нужны крепёж и уход.','Natural appearance; requires fixings and maintenance.'),('Орындықтар, терраса','Скамьи, настил','Benches, decking')),
 (('Кортен болаты','Кортеновская сталь','Weathering steel'),('Металл','Металл','Metal'),('Қорғаныш патина; су ағатын жердегі дақтарды ескеріңіз.','Защитная патина; учитывайте стоки и пятна.','Protective patina; consider runoff staining.'),('Гүлсауыт, қоршау','Кашпо, ограждения','Planters, screens')),
 (('EPDM жабын','EPDM-покрытие','EPDM surfacing'),('Полимер','Полимер','Polymer'),('Серпімді; соққы сіңіруі жүйе қалыңдығына байланысты.','Упругое; амортизация зависит от толщины системы.','Resilient; impact attenuation depends on system thickness.'),('Ойын алаңы','Детская площадка','Playground')),
 (('Су өткізгіш жабын','Водопроницаемое покрытие','Permeable paving'),('Бетон','Бетон','Concrete'),('Су сіңіруге көмектеседі; негізі мен күтімі маңызды.','Способствует инфильтрации; важны основание и уход.','Supports infiltration; base and maintenance matter.'),('Аула, тұрақ','Двор, парковка','Courtyards, parking')),
 (('Кірпіш','Кирпич','Brick'),('Керамика','Керамика','Ceramic'),('Жылы фактура; сыртқы қолдануға сай марка қажет.','Тёплая фактура; нужна марка для наружного применения.','Warm texture; specify exterior-rated products.'),('Шағын қабырға, төсем','Стенки, мощение','Low walls, paving')),
 (('Мырышталған болат','Оцинкованная сталь','Galvanized steel'),('Металл','Металл','Metal'),('Коррозиядан қорғаныс; жабынның бүтіндігін тексеріңіз.','Защита от коррозии; проверяйте целостность покрытия.','Corrosion protection; check coating integrity.'),('Пергола, тірек','Перголы, опоры','Pergolas, supports')),
]


def render_materials():
    st.title(L('Архитектуралық материалдар кітапханасы','Библиотека архитектурных материалов','Architectural materials library'))
    st.caption(L('Алдын ала таңдау. Нақты сипаттамалар өндіруші құжаты мен жоба талаптарына байланысты.','Предварительный выбор. Точные характеристики зависят от паспорта производителя и проекта.','Preliminary selection. Exact specifications depend on product data and project requirements.'))
    query=st.text_input(L('Материал іздеу','Поиск материала','Search materials')).casefold().strip()
    idx={'KZ':0,'RU':1,'EN':2}.get(st.session_state.get('lang'),0)
    cats=sorted({m[1][idx] for m in MATERIALS});all_label=L('Барлығы','Все','All')
    cat=st.selectbox(L('Санат','Категория','Category'),[all_label]+cats)
    cols=st.columns(2);n=0
    for name,category,properties,use in MATERIALS:
        if query and query not in ' '.join(name+category+properties+use).casefold(): continue
        if cat!=all_label and category[idx]!=cat: continue
        with cols[n%2],st.container(border=True):
            st.subheader(name[idx]);st.caption(category[idx]);st.write(properties[idx]);st.write(L('Қолданылуы: ','Применение: ','Uses: ')+use[idx])
        n+=1
    if not n: st.info(L('Материал табылмады','Материал не найден','No matching materials'))


# Workspace Plus overrides: keep existing private data helpers and all other functions.
from materials_library import render_materials
from notes_board import render_notes
from my_projects import render_projects, render_achievements
def tr(key):
    labels = {
        "projects": L(
            "Менің жобаларым",
            "Мои проекты",
            "My projects"
        ),
        "images": L(
            "Менің визуализацияларым",
            "Мои визуализации",
            "My visualizations"
        ),
        "achievements": L(
            "Жетістіктерім",
            "Мои достижения",
            "My achievements"
        ),
        "notes": L(
            "Жеке блокнот",
            "Личный блокнот",
            "Personal notebook"
        ),
        "materials": L(
            "Материалдар кітапханасы",
            "Библиотека материалов",
            "Materials library"
        ),
        "gallery": L(
            "Галерея",
            "Галерея",
            "Gallery"
        )
    }
    return labels.get(key, key)
