"""Private notes board using the existing owner-filtered workspace helpers."""
from datetime import datetime, timezone
from html import escape
import uuid
import streamlit as st
import portal

CATS={'idea':('Идея','Идея','Idea'),'project':('Жоба','Проект','Project'),'study':('Оқу','Учёба','Study'),'other':('Басқа','Другое','Other')}
COLORS={'cream':('Бежевый','Бежевый','Cream'),'rose':('Қызғылт','Розовый','Rose'),'sage':('Жасыл','Зелёный','Sage'),'blue':('Көк','Голубой','Blue')}
TINT={'cream':'#b98c65','rose':'#ad6077','sage':'#73936f','blue':'#6889ac'}
def now(): return datetime.now(timezone.utc).isoformat()
def L(k,r,e): return (k,r,e)[{'KZ':0,'RU':1,'EN':2}.get(st.session_state.get('lang'),0)]
def translated(d,k): return L(*d[k])
def card_text(s): return escape(str(s or '')).replace('\n','<br>')

def editor(row, key):
    from workspace import insert, modify
    rid=row.get('id');category=row.get('category','idea');color=row.get('color','cream')
    checklist=row.get('checklist') or []
    with st.form('usnotes_form_'+key):
        title=st.text_input(L('Тақырып','Заголовок','Title'),value=row.get('title',''),max_chars=120)
        body=st.text_area(L('Жазба','Заметка','Note'),value=row.get('body',''),height=130,max_chars=10000)
        c1,c2=st.columns(2)
        with c1: cat=st.selectbox(L('Санат','Категория','Category'),list(CATS),index=list(CATS).index(category) if category in CATS else 0,format_func=lambda x:translated(CATS,x))
        with c2: col=st.selectbox(L('Түсі','Цвет','Colour'),list(COLORS),index=list(COLORS).index(color) if color in COLORS else 0,format_func=lambda x:translated(COLORS,x))
        tasks=st.text_area(L('Тапсырмалар (әр жолға біреуден)','Задачи (по одной на строку)','Checklist (one task per line)'),value='\n'.join(str(x.get('text','')) for x in checklist if isinstance(x,dict)),max_chars=3000)
        pin=st.checkbox(L('Маңызды жазба','Закрепить','Pin'),value=bool(row.get('pinned')))
        if st.form_submit_button(L('Сақтау','Сохранить','Save'),type='primary'):
            if not title.strip(): st.warning(L('Тақырып енгізіңіз','Введите заголовок','Enter a title'));return
            old={x.get('text'):bool(x.get('done')) for x in checklist if isinstance(x,dict)}
            lines=list(dict.fromkeys(x.strip()[:250] for x in tasks.splitlines() if x.strip()))[:30]
            data={'title':title.strip(),'body':body,'category':cat,'color':col,'pinned':pin,'checklist':[{'text':x,'done':old.get(x,False)} for x in lines],'updated_at':now()}
            if rid: modify('urban_v6_notes',rid,data)
            else: insert('urban_v6_notes',{'id':str(uuid.uuid4()),**data})
            st.session_state.pop('usnotes_new',None);st.rerun()

def render_notes():
    from workspace import own, modify, error
    if not portal.owner(): return
    st.header(L('Жеке блокнот','Личный блокнот','Personal notebook'))
    st.caption(L('Идеяларыңызды, тапсырмаларды және жобалық жазбаларды сақтаңыз.','Сохраняйте идеи, задачи и проектные заметки.','Keep ideas, tasks and project notes together.'))
    try:
        if st.button(L('Жаңа жазба','Новая заметка','New note'),key='usnotes_add',icon=':material/add:',type='primary'): st.session_state.usnotes_new=not st.session_state.get('usnotes_new',False)
        if st.session_state.get('usnotes_new'): editor({},'new')
        a,b=st.columns(2)
        with a: q=st.text_input(L('Іздеу','Поиск','Search'),key='usnotes_query').casefold().strip()
        with b: view=st.selectbox(L('Көрініс','Вид','View'),['active','pinned','archived'],format_func=lambda x:{'active':L('Белсенді','Активные','Active'),'pinned':L('Бекітілген','Закреплённые','Pinned'),'archived':L('Архив','Архив','Archive')}[x],key='usnotes_view')
        rows=own('urban_v6_notes',order='pinned.desc,updated_at.desc',limit=100)
        rows=[r for r in rows if (bool(r.get('archived'))==(view=='archived')) and (view!='pinned' or r.get('pinned')) and (not q or q in (r['title']+' '+r.get('body','')+' '+str(r.get('checklist',''))).casefold())]
        if not rows: st.info(L('Жазбалар жоқ','Заметок нет','No notes'));return
        cols=st.columns(2)
        for i,row in enumerate(rows):
            rid=row['id']; color=TINT.get(row.get('color'),'#b98c65')
            with cols[i%2],st.container(border=True):
                st.markdown(f'<div style="height:5px;background:{color};border-radius:8px"></div>',unsafe_allow_html=True)
                st.subheader(('📌 ' if row.get('pinned') else '')+row['title']);st.caption(translated(CATS,row.get('category') if row.get('category') in CATS else 'other')+' · '+str(row.get('updated_at',row.get('created_at','')))[:10])
                if row.get('body'): st.markdown(f'<div style="overflow-wrap:anywhere;line-height:1.6">{card_text(row["body"])}</div>',unsafe_allow_html=True)
                tasks=row.get('checklist') or []
                if tasks:
                    st.progress(sum(bool(t.get('done')) for t in tasks)/len(tasks))
                    for j,t in enumerate(tasks):
                        checked=st.checkbox(str(t.get('text','')),value=bool(t.get('done')),key=f'usnotes_check_{rid}_{j}_{bool(t.get("done"))}')
                        if checked!=bool(t.get('done')):
                            updated=[dict(x) for x in tasks];updated[j]['done']=checked
                            modify('urban_v6_notes',rid,{'checklist':updated,'updated_at':now()});st.rerun()
                c,d=st.columns(2)
                with c:
                    if st.button(L('Бекіту / алу','Закрепить / снять','Pin / unpin'),key='usnotes_pin_'+rid,icon=':material/push_pin:'):
                        modify('urban_v6_notes',rid,{'pinned':not row.get('pinned'),'updated_at':now()});st.rerun()
                with d:
                    if st.button(L('Қалпына келтіру','Восстановить','Restore') if row.get('archived') else L('Архивтеу','В архив','Archive'),key='usnotes_archive_'+rid,icon=':material/archive:'):
                        modify('urban_v6_notes',rid,{'archived':not row.get('archived'),'updated_at':now()});st.rerun()
                with st.expander(L('Өңдеу','Редактировать','Edit')): editor(row,rid)
                with st.expander(L('Өшіру','Удалить','Delete')):
                    if st.button(L('Біржола өшіру','Удалить навсегда','Delete permanently'),key='usnotes_del_'+rid): modify('urban_v6_notes',rid);st.rerun()
    except Exception: error()
