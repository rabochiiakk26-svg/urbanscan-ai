"""UrbanScan AI PDF export. No AI requests; only the existing assessment."""
from datetime import datetime
from zoneinfo import ZoneInfo
from io import BytesIO
from pathlib import Path
from xml.sax.saxutils import escape

from PIL import Image
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image as PDFImage, Table, TableStyle

CRITERIA = ('green', 'access', 'comfort', 'safety')
LABELS = {
    'KZ': {'title': 'Қалалық ортаны талдау есебі', 'date': 'Есеп жасалған күн', 'location': 'Мекенжай', 'unspecified': 'Көрсетілмеген', 'download': 'PDF есебін жүктеу', 'error': 'PDF жасау мүмкін болмады. Әзірлеушіге хабарласыңыз.', 'page': 'Бет'},
    'RU': {'title': 'Отчёт об анализе городской среды', 'date': 'Дата формирования отчёта', 'location': 'Адрес', 'unspecified': 'Не указан', 'download': 'Скачать PDF-отчёт', 'error': 'Не удалось создать PDF. Обратитесь к разработчику.', 'page': 'Страница'},
    'EN': {'title': 'Urban environment assessment report', 'date': 'Report date', 'location': 'Address', 'unspecified': 'Not specified', 'download': 'Download PDF report', 'error': 'Unable to create the PDF. Contact the developer.', 'page': 'Page'},
}
WINE = colors.HexColor('#641D32')
DEEP = colors.HexColor('#40101F')
SAND = colors.HexColor('#F5F0EB')
GOLD = colors.HexColor('#B98C65')


def register_fonts():
    # Installed by packages.txt on Streamlit Community Cloud (Debian).
    root = Path('/usr/share/fonts/truetype/dejavu')
    for name, filename in [('UrbanRegular', 'DejaVuSans.ttf'), ('UrbanBold', 'DejaVuSans-Bold.ttf')]:
        if name not in pdfmetrics.getRegisteredFontNames():
            pdfmetrics.registerFont(TTFont(name, str(root / filename)))


def create_pdf(result, photo, address, lang, tr):
    if not result or not result.get('is_urban') or not photo:
        raise ValueError('No valid urban assessment')
    register_fonts()
    labels = LABELS[lang]
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, leftMargin=44, rightMargin=44,
                            topMargin=60, bottomMargin=55, title=labels['title'],
                            author='ARCHIQueens / UrbanScan AI')
    base = ParagraphStyle('body', fontName='UrbanRegular', fontSize=10, leading=15,
                          textColor=DEEP, spaceAfter=7, alignment=TA_LEFT, splitLongWords=1)
    heading = ParagraphStyle('heading', parent=base, fontName='UrbanBold', fontSize=14,
                             leading=19, textColor=WINE, spaceBefore=12, spaceAfter=7, keepWithNext=True)
    title = ParagraphStyle('title', parent=heading, fontSize=23, leading=29, spaceBefore=0, spaceAfter=14)
    small = ParagraphStyle('small', parent=base, fontSize=9, leading=13)
    score_style = ParagraphStyle('score', parent=heading, fontSize=25, leading=32, spaceBefore=0)
    card_title = ParagraphStyle('card_title', parent=base, fontName='UrbanBold', textColor=WINE, fontSize=11, leading=16)
    story = []
    def p(value, style=base):
        # AI output and address are data, never ReportLab markup.
        return Paragraph(escape(str(value)).replace('\n', '<br/>'), style)
    story.append(p('ARCHIQueens  /  АЖиОЗ-25-4', small))
    story.append(p(labels['title'], title))
    date = datetime.now(ZoneInfo('Asia/Almaty')).strftime('%d.%m.%Y')
    story.append(p(f"{labels['date']}: {date}", small))
    story.append(p(f"{labels['location']}: {address or labels['unspecified']}"))
    with Image.open(BytesIO(photo)) as im:
        w, h = im.size
    ratio = min(doc.width / w, 205 / h)
    story.append(PDFImage(BytesIO(photo), width=w*ratio, height=h*ratio))
    story.append(Spacer(1, 12))
    scores = [result[k]['score'] for k in CRITERIA]
    total = round(sum(scores)/4) if all(s is not None for s in scores) else None
    story.append(p(tr('overall'), heading))
    story.append(p(f'{total}/100' if total is not None else '—', score_style))
    story.append(p(tr('ai_average') if total is not None else tr('ai_insufficient'), small))
    story.append(p(tr('criteria'), heading))
    for key in CRITERIA:
        value = result[key]['score']
        # Separate heading and splittable body, so long evidence can span pages.
        bar = Table([[p(tr(key), card_title), p(f'{value}/100' if value is not None else '—', card_title)]], colWidths=[doc.width-85, 85])
        bar.setStyle(TableStyle([('BACKGROUND', (0,0),(-1,-1), SAND), ('LINEBELOW',(0,0),(-1,-1),0.6,GOLD), ('VALIGN',(0,0),(-1,-1),'TOP'), ('TOPPADDING',(0,0),(-1,-1),7), ('BOTTOMPADDING',(0,0),(-1,-1),4)]))
        bar.keepWithNext = True
        story.extend([bar, Spacer(1,5), p(result[key]['evidence'])])
    story.extend([p(tr('description'), heading), p(result['description'])])
    for key in ('issues','recommendations'):
        story.append(p(tr(key), heading))
        for i, item in enumerate(result[key], 1):
            story.append(p(f'{i}. {item}'))
        if not result[key]:
            story.append(p(tr('ai_no_findings')))
    story.extend([p(tr('limits_title'), heading), p(tr('limits'), small)])
    def page(canvas, document):
        w,h = A4
        canvas.saveState()
        canvas.setFillColor(WINE)
        canvas.rect(0,h-9,w,9,fill=1,stroke=0)
        canvas.setFont('UrbanBold',10)
        canvas.drawString(44,h-32,'UrbanScan AI')
        canvas.setStrokeColor(GOLD)
        canvas.line(44,43,w-44,43)
        canvas.setFont('UrbanRegular',8)
        canvas.setFillColor(DEEP)
        canvas.drawString(44,29,'ARCHIQueens')
        canvas.drawRightString(w-44,29,f"{labels['page']} {document.page}")
        canvas.restoreState()
    doc.build(story, onFirstPage=page, onLaterPages=page)
    return buffer.getvalue()


def render_pdf_download(result, photo, address, lang, tr):
    import streamlit as st
    labels = LABELS[lang]
    if not result or not result.get('is_urban') or not photo:
        st.button(tr('pdf'), disabled=True, key='pdf_disabled', use_container_width=True)
        return
    try:
        data = create_pdf(result, photo, address, lang, tr)
    except Exception:
        st.error(labels['error'])
        return
    st.download_button(labels['download'], data=data, file_name=f'UrbanScanAI_{lang}.pdf',
                       mime='application/pdf', key='pdf_download', use_container_width=True)
