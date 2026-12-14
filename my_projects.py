"""Private visual project dashboard. Stage indicators reflect attachments or user confirmation."""
import base64
from datetime import datetime,timezone
import uuid
import streamlit as st
import portal

def L(k,r,e): return (k,r,e)[{'KZ':0,'RU':1,'EN':2}.get(st.session_state.get('lang'),0)]
def now(): return datetime.now(timezone.utc).isoformat()
def editor(row, visuals, current_input, key):
    from workspace import jpeg, insert, modify
    import urban_pages
    rid=row.get('id');names={x['id']:x['title'] for x in visuals};options=[None]+list(names);vid=row.get('visualization_id')
    with st.form('usproj_form_'+key):
        title=st.text_input(L('Жоба атауы','Название проекта','Project title'),value=row.get('title',''),max_chars=120)
        desc=st.text_area(L('Жобаның мақсаты','Цель проекта','Project goal'),value=row.get('description',''),max_chars=4000,height=100)
        cover=st.file_uploader(L('Мұқаба фотосы','Обложка проекта','Cover photo'),type=['jpg','jpeg','png'],key='usproj_cover_'+key)
        remove=st.checkbox(L('Жеке мұқабаны өшіру','Убрать обложку','Remove custom cover'),value=False) if row.get('cover_b64') else False
        pick=st.selectbox(L('Сақталған визуализация','Сохранённая визуализация','Saved visualization'),options,index=options.index(vid) if vid in options else 0,format_func=lambda x:names.get(x,L('Таңдалмаған','Не выбрана','None')))
        attach=st.checkbox(L('Ағымдағы талдауды тіркеу / жаңарту','Прикрепить / обновить текущий анализ','Attach / update current analysis'))
        budget=st.checkbox(L('Бюджет есептелді','Бюджет рассчитан','Budget calculated'),value=bool(row.get('budget_done')))
        pdf=st.checkbox(L('PDF есеп дайын','PDF-отчёт готов','PDF report ready'),value=bool(row.get('pdf_done')))
        if st.form_submit_button(L('Жобаны сақтау','Сохранить проект','Save project'),type='primary'):
            if not title.strip(): st.warning(L('Атау енгізіңіз','Введите название','Enter a title'));return
            result=urban_pages.current_result(current_input) if attach else row.get('analysis')
            if attach and not result: st.warning(L('Ағымдағы талдау жоқ','Нет текущего анализа','No current analysis'));return
            image=None if remove else row.get('cover_b64')
            if cover:
                try:
                    if cover.size>12*1024*1024: raise ValueError('Too large')
                    image=jpeg(cover.getvalue())
                except Exception: st.error(L('Фотосуретті өңдеу мүмкін болмады','Не удалось обработать фото','Could not process the photo'));return
            data={'title':title.strip(),'description':desc,'analysis':result,'visualization_id':pick,'cover_b64':image,'budget_done':budget,'pdf_done':pdf,'updated_at':now()}
            if rid: modify('urban_v6_projects',rid,data)
            else: insert('urban_v6_projects',{'id':str(uuid.uuid4()),**data})
            st.session_state.pop('usproj_new',None);st.rerun()

def progress(row, valid_visuals):
    return [bool(row.get('analysis')),row.get('visualization_id') in valid_visuals,bool(row.get('budget_done')),bool(row.get('pdf_done'))]

def render_projects(current_input):
    from workspace import own, modify, error
    if not portal.owner(): return
    st.header(L('Менің жобаларым','Мои проекты','My projects'))
    st.caption(L('Талдаудан дайын концепцияға дейінгі барлық кезеңдер бір жерде.','Все этапы от анализа до готовой концепции в одном месте.','All stages from assessment to concept in one place.'))
    try:
        visuals=own('urban_v6_visuals','id,title',order='created_at.desc');valid={v['id'] for v in visuals}
        rows=own('urban_v6_projects','id,title,description,analysis,visualization_id,cover_b64,budget_done,pdf_done,created_at,updated_at',order='updated_at.desc',limit=30)
        m=st.columns(3)
        for col,label,val in zip(m,[L('Жобалар','Проекты','Projects'),L('Дайындалуда','В работе','In progress'),L('Аяқталған','Завершённые','Completed')],[len(rows),sum(not all(progress(r,valid)) for r in rows),sum(all(progress(r,valid)) for r in rows)]): col.metric(label,val)
        if st.button(L('Жаңа жоба','Новый проект','New project'),key='usproj_add',type='primary',icon=':material/add:'): st.session_state.usproj_new=not st.session_state.get('usproj_new',False)
        if st.session_state.get('usproj_new'):
            with st.container(border=True): editor({},visuals,current_input,'new')
        q=st.text_input(L('Жобаны іздеу','Поиск проекта','Search projects'),key='usproj_q').casefold().strip()
        rows=[r for r in rows if not q or q in (r['title']+' '+r.get('description','')).casefold()]
        if not rows: st.info(L('Жоба жоқ. Жаңа жобадан бастаңыз.','Нет проектов. Создайте новый.','No projects. Create a new one.'));return
        for row in rows:
            rid=row['id'];vid=row.get('visualization_id');flags=progress(row,valid);p=sum(flags)*25
            with st.container(border=True):
                image=row.get('cover_b64');visual=None
                if vid in valid:
                    v=portal.db('GET','urban_v6_visuals',{'owner_id':'eq.'+portal.owner(),'id':'eq.'+vid,'select':'image_b64,title','limit':1}) or []
                    if v: visual=v[0]
                if not image and visual: image=visual.get('image_b64')
                if image: st.image(base64.b64decode(image),use_container_width=True)
                else: st.markdown(f'<div style="background:linear-gradient(120deg,#40101f,#641d32);padding:42px;border-radius:14px;color:#f5f0eb;font-size:22px;text-align:center">URBANSCAN AI<br><small>{L("ЖОБА МҰҚАБАСЫ","ОБЛОЖКА ПРОЕКТА","PROJECT COVER")}</small></div>',unsafe_allow_html=True)
                st.subheader(row['title']);st.caption((L('Аяқталған','Завершён','Completed') if p==100 else L('Дайындалуда','В работе','In progress') if p else L('Жоба нобайы','Черновик','Draft'))+' · '+str(row.get('updated_at',''))[:10])
                if row.get('description'): st.text(row['description'])
                st.markdown('**'+L('Жоба кезеңдері','Этапы проекта','Project stages')+'**')
                labels=[L('Аумақты талдау','Анализ территории','Site analysis'),L('ЖИ визуализациясы','ИИ-визуализация','AI visualization'),L('Бюджетті есептеу','Расчёт бюджета','Budget calculation'),L('PDF есеп дайындау','Подготовка PDF','PDF report')]
                for flag,label in zip(flags,labels): st.write(('✅ ' if flag else '○ ')+label)
                st.progress(p/100,text=L('Жоба','Проект','Project')+f' · {p}%')
                with st.expander(L('Жобаны ашу / өңдеу','Открыть / редактировать','Open / edit')): editor(row,visuals,current_input,rid)
                if row.get('analysis'):
                    with st.expander(L('Сақталған талдау','Сохранённый анализ','Saved analysis')): st.json(row['analysis'],expanded=False)
                if visual:
                    with st.expander(L('Визуализацияны көру','Посмотреть визуализацию','View visualization')):
                        raw=base64.b64decode(visual['image_b64']);st.image(raw,use_container_width=True);st.download_button(L('Жүктеу','Скачать','Download'),raw,'UrbanScan.jpg','image/jpeg',key='usproj_download_'+rid)
                with st.expander(L('Жобаны өшіру','Удалить проект','Delete project')):
                    if st.button(L('Біржола өшіру','Удалить навсегда','Delete permanently'),key='usproj_del_'+rid): modify('urban_v6_projects',rid);st.rerun()
        st.caption(L('Бюджет және PDF кезеңдерін өзіңіз белгілейсіз. Талдау мен визуализация тіркелген деректерден анықталады.','Бюджет и PDF отмечаются вручную. Анализ и визуализация определяются по прикреплённым данным.','Budget and PDF are manually confirmed. Assessment and visualization reflect attached records.'))
    except Exception: error()


def render_achievements():
    from workspace import own,error
    from html import escape
    if not portal.owner(): return
    st.header(L('Жетістіктерім','Мои достижения','My achievements'))
    try:
        counts={k:len(own(t,'id',limit=100)) for k,t in [('analysis','urban_history'),('visual','urban_v6_visuals'),('project','urban_v6_projects'),('note','urban_v6_notes')]}
        # Preserve the six existing award names and thresholds.
        badges=[('Urban Explorer','analysis',1,'compass'),('AI Designer','visual',1,'design'),('Project Creator','project',1,'folder'),('Design Master','visual',5,'image'),('Urban Expert','analysis',10,'trophy'),('Idea Collector','note',5,'note')]
        labels={'analysis':L('Талдау','Анализы','Analyses'),'visual':L('Визуализация','Визуализации','Visualizations'),'project':L('Жоба','Проекты','Projects'),'note':L('Жазба','Заметки','Notes')}
        paths={'compass':'<circle cx="12" cy="12" r="9"/><path d="m15 9-2 5-5 2 2-5z"/>','design':'<path d="M12 3v4m-1 0-6 14m8-14 6 14M7 15h10"/><circle cx="12" cy="6" r="2"/>','folder':'<path d="M3 7h7l2 2h9v11H3z"/>','image':'<rect x="3" y="3" width="18" height="18" rx="3"/><circle cx="8" cy="8" r="2"/><path d="m3 18 6-6 4 4 3-3 5 5"/>','trophy':'<path d="M7 3h10v7a5 5 0 0 1-10 0zM7 5H3v3a4 4 0 0 0 4 4m10-7h4v3a4 4 0 0 1-4 4M12 15v5m-5 1h10"/>','note':'<rect x="5" y="3" width="15" height="18" rx="2"/><path d="M3 7h4m-4 5h4m-4 5h4m4-8h5m-5 4h5"/>'}
        done=sum(counts[k]>=target for _,k,target,_ in badges)
        st.caption(L('Ашылған жетістіктер','Открытые достижения','Unlocked achievements')+f' · {done}/{len(badges)}')
        html=[]
        for name,k,target,icon in badges:
            n=counts[k];unlocked=n>=target
            status=L('Ашылды','Открыто','Unlocked') if unlocked else L('Құлыптаулы','Закрыто','Locked')
            html.append(f'<article class="usaward {"unlocked" if unlocked else "locked"}"><div class="usawardicon"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">{paths[icon]}</svg></div><h3>{escape(name)}</h3><p>{escape(labels[k])}: {min(n,target)}/{target}</p><div class="usawardtrack"><span style="width:{min(100,n*100/target):.1f}%"></span></div><small>{escape(status)}</small></article>')
        st.markdown('''<style>.usawardgrid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px}.usaward{background:var(--f-card,#fff);border:1px solid var(--f-line,#e3d4c8);border-radius:18px;padding:22px;text-align:center}.usawardicon{border-radius:50%;width:65px;height:65px;display:grid;place-items:center;margin:0 auto 12px;background:#641d32;color:#efd1aa}.usawardicon svg{width:33px;height:33px}.usaward.locked .usawardicon{background:#b9aa9a42;color:#a28e7d}.usaward h3{font-size:17px;margin:8px 0}.usawardtrack{background:#b98c6530;border-radius:9px;height:7px;overflow:hidden;margin:12px 0}.usawardtrack span{display:block;background:#b98c65;height:100%;border-radius:9px}.usaward small{color:var(--f-muted,#805e52)}@media(max-width:650px){.usawardgrid{grid-template-columns:repeat(2,minmax(0,1fr))}.usaward{padding:14px}}</style><div class="usawardgrid">'''+''.join(html)+'</div>',unsafe_allow_html=True)
        st.caption(L('Жетістіктер нақты сақталған жұмыстар бойынша есептеледі.','Достижения рассчитываются по реально сохранённым работам.','Achievements reflect actual saved work.'))
    except Exception: error()
