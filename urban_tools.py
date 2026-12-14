"""Radar, manual budget and contextual AI chat. No extra pip dependencies."""
import base64
import csv
import hashlib
import io
from html import escape

import streamlit as st
from feature_text import text

CRITERIA = ('green','access','comfort','safety')
LANGUAGE = {'KZ':'Kazakh','RU':'Russian','EN':'English'}


def radar_svg(scores, labels):
    """Missing scores are never treated as zero or connected into a polygon."""
    cx, cy, r = 260, 165, 108
    directions = [(0,-1),(1,0),(0,1),(-1,0)]
    def point(i, value):
        dx,dy = directions[i]
        return cx+dx*r*value/100, cy+dy*r*value/100
    def points(value):
        return ' '.join(f'{x:.2f},{y:.2f}' for x,y in (point(i,value) for i in range(4)))
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 520 330" role="img">',
             '<rect width="520" height="330" rx="18" fill="#fff"/>',
             '<g stroke="#E3D5CA" stroke-width="1" fill="none">']
    for v in (25,50,75,100):
        parts.append(f'<polygon points="{points(v)}"/>')
    for i in range(4):
        x,y=point(i,100)
        parts.append(f'<line x1="{cx}" y1="{cy}" x2="{x}" y2="{y}"/>')
    parts.append('</g>')
    for v in (25,50,75,100):
        x,y=point(0,v)
        parts.append(f'<text x="{x+7}" y="{y+4}" font-size="10" fill="#795A48">{v}</text>')
    if all(v is not None for v in scores):
        p=' '.join(f'{x:.2f},{y:.2f}' for x,y in (point(i,v) for i,v in enumerate(scores)))
        parts.append(f'<polygon points="{p}" fill="#641D32" fill-opacity=".22" stroke="#641D32" stroke-width="3"/>')
    for i,v in enumerate(scores):
        if v is not None:
            x,y=point(i,v)
            parts.append(f'<circle cx="{x}" cy="{y}" r="5" fill="#641D32" stroke="white" stroke-width="1.5"/>')
    positions=[(260,23),(442,151),(260,299),(78,151)]
    for (x,y),label,v in zip(positions,labels,scores):
        parts.append(f'<text x="{x}" y="{y}" text-anchor="middle" font-family="Arial,sans-serif" font-size="13" fill="#40101F">{escape(label)}</text>')
        value='—' if v is None else f'{v}/100'
        parts.append(f'<text x="{x}" y="{y+19}" text-anchor="middle" font-family="Arial,sans-serif" font-size="15" font-weight="bold" fill="#641D32">{value}</text>')
    return ''.join(parts)+'</svg>'


def render_radar(result, lang, tr):
    st.subheader(text(lang,'radar'))
    scores=[result[k]['score'] for k in CRITERIA]
    labels=[tr(k) for k in CRITERIA]
    svg=radar_svg(scores,labels)
    data=base64.b64encode(svg.encode()).decode('ascii')
    alt=escape('; '.join(f'{a}: {b if b is not None else "—"}' for a,b in zip(labels,scores)),quote=True)
    st.markdown(f'<div style="max-width:650px;margin:0 auto"><img src="data:image/svg+xml;base64,{data}" alt="{alt}" style="width:100%;height:auto;border-radius:18px"></div>',unsafe_allow_html=True)
    st.caption(text(lang,'radar_note'))
    if any(v is None for v in scores):
        st.caption(text(lang,'missing'))


def budget_totals(rows, other, reserve_pct):
    subtotal=sum(q*p for _,q,p in rows)+other
    return subtotal,subtotal*(1+reserve_pct/100)


def render_budget(lang, identity):
    t=lambda k:text(lang,k)
    prefix='budget_'+identity[:16]+'_'+lang
    with st.expander(t('budget'),expanded=True):
        st.caption(t('budget_note'))
        rows=[]
        for k in ('paving','trees','benches','lights','ramp'):
            st.markdown('**'+t(k)+'**')
            a,b=st.columns(2)
            with a:
                q=st.number_input(t('qty'),min_value=0.0,max_value=1e7,value=0.0,step=1.0,key=prefix+k+'q')
            with b:
                p=st.number_input(t('price'),min_value=0.0,max_value=1e9,value=0.0,step=100.0,key=prefix+k+'p')
            rows.append((t(k),q,p))
        other=st.number_input(t('other'),min_value=0.0,max_value=1e12,value=0.0,step=1000.0,key=prefix+'other')
        reserve=st.slider(t('reserve'),0,50,10,key=prefix+'reserve')
        subtotal,total=budget_totals(rows,other,reserve)
        st.caption(f'{t("subtotal")}: {subtotal:,.2f} ₸')
        st.metric(t('total'),f'{total:,.2f} ₸')
        st.caption(t('budget_limit'))
        buff=io.StringIO(); writer=csv.writer(buff)
        writer.writerow([t('item'),t('qty'),t('price'),'₸'])
        for name,q,p in rows:
            writer.writerow([name,q,p,round(q*p,2)])
        writer.writerow([t('other'),'','',other]);writer.writerow([t('subtotal'),'','',round(subtotal,2)])
        writer.writerow([t('reserve'),reserve,'',round(subtotal*reserve/100,2)])
        writer.writerow([t('total'),'','',round(total,2)])
        st.download_button(t('budget_download'),buff.getvalue().encode('utf-8-sig'),file_name='UrbanScan_budget.csv',mime='text/csv',key=prefix+'download')


def render_architect(*args, **kwargs):
    """Compatibility entry point: use the authenticated standalone chat."""
    lang=st.session_state.get('lang','KZ')
    st.button(text(lang,'architect'), key='v5_legacy_architect_link', on_click=lambda: st.session_state.update(page='architect'))
