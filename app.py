"""UrbanScan AI — stage 1. A Streamlit interface, without AI calls."""
import base64
import hashlib
import io
import json
from html import escape
from pathlib import Path

import streamlit as st
from PIL import Image, ImageOps, UnidentifiedImageError
from translations import LANGUAGES, TRANSLATIONS
import portal

st.set_page_config(page_title="UrbanScan AI", page_icon="🏙️", layout="wide")

PAGES = ("home", "analysis", "history", "account",
         "about", "team", "support")
CRITERIA = ("green", "access", "comfort", "safety")
MAX_BYTES = 10 * 1024 * 1024
MAX_PIXELS = 24_000_000
# Keep application state separate from widget state so navigating does not erase input.
DEFAULTS = {
    "lang": "KZ", "page": "home", "photo_bytes": None, "preview_bytes": None,
    "photo_name": "", "image_error": None, "address_value": "",
    "submitted": None, "missing_photo": False, "upload_version": 0,
}
for key, value in DEFAULTS.items():
    st.session_state.setdefault(key, value)


def tr(key):
    if key in portal.TEXT:
        return portal.t(key)
    return TRANSLATIONS[st.session_state.lang][key]


def set_page(page):
    st.session_state.page = page
    st.session_state.pop("nav_widget", None)


def change_language():
    st.session_state.lang = st.session_state.language_widget
    st.session_state.pop("nav_widget", None)
    # Labels and placeholders participate in widget identity in Streamlit 1.45.
    # Restore the address from independent state when the language changes.
    st.session_state.pop("address_widget", None)


def change_navigation():
    st.session_state.page = st.session_state.nav_widget


def clear_submission():
    st.session_state.submitted = None
    st.session_state.missing_photo = False


def reset_photo():
    for key in ("photo_bytes", "preview_bytes", "image_error"):
        st.session_state[key] = None
    st.session_state.photo_name = ""
    clear_submission()


def remove_photo():
    reset_photo()
    # A new widget key clears the native uploader without modifying its value.
    st.session_state.upload_version += 1


def validate_photo(data, name):
    """Return (preview bytes, error translation key). No network calls."""
    if Path(name).suffix.lower() not in (".jpg", ".jpeg", ".png"):
        return None, "bad_format"
    if len(data) > MAX_BYTES:
        return None, "too_big"
    try:
        with Image.open(io.BytesIO(data)) as image:
            if image.format not in ("JPEG", "PNG"):
                return None, "bad_format"
            if image.width * image.height > MAX_PIXELS:
                return None, "too_many_pixels"
            image.verify()
        with Image.open(io.BytesIO(data)) as image:
            preview = ImageOps.exif_transpose(image).convert("RGB")
            preview.thumbnail((1600, 1600))
            buffer = io.BytesIO()
            preview.save(buffer, format="JPEG", quality=88)
            return buffer.getvalue(), None
    except Image.DecompressionBombError:
        return None, "too_many_pixels"
    except (UnidentifiedImageError, OSError, ValueError, SyntaxError):
        return None, "bad_image"


def on_upload(widget_key):
    uploaded = st.session_state.get(widget_key)
    reset_photo()
    if uploaded is None:
        return
    raw = uploaded.getvalue()
    preview, error = validate_photo(raw, uploaded.name)
    st.session_state.image_error = error
    if not error:
        st.session_state.photo_bytes = raw
        st.session_state.preview_bytes = preview
        st.session_state.photo_name = uploaded.name


def change_address():
    st.session_state.address_value = st.session_state.address_widget
    clear_submission()


def current_input():
    if st.session_state.photo_bytes is None:
        return None
    return (hashlib.sha256(st.session_state.photo_bytes).hexdigest(),
            st.session_state.address_value.strip())


def prepare_analysis():
    # IMPORTANT: this is validation only. No AI, no fake score, no fake report.
    st.session_state.submitted = current_input()
    st.session_state.missing_photo = st.session_state.submitted is None


# All visual design is contained here; no external fonts, photos or scripts required.
CSS = """
<style>
:root { --wine:#641D32; --deep:#40101F; --sand:#F5F0EB; --gold:#B98C65; }
.stApp { background:var(--sand); color:var(--deep); }
[data-testid="stHeader"] { background:var(--sand); }
[data-testid="stToolbar"] { visibility:hidden; }
.block-container { max-width:1160px; padding-top:2.4rem; padding-bottom:3rem; }
h1,h2,h3 { color:var(--deep); letter-spacing:-.035em; }
h1 { font-family:Georgia,'Times New Roman',serif; font-weight:500; }
.brand {font-family:Georgia,'Times New Roman',serif;font-size:clamp(1.7rem,4vw,2.7rem);line-height:1.1;font-weight:600;color:var(--wine);}
.eyebrow {color:#855F43;font-size:.72rem;letter-spacing:.15em;font-weight:700;text-transform:uppercase;margin:.25rem 0 .65rem;}
.hero {display:grid;grid-template-columns:1.08fr .92fr;align-items:center;gap:1rem;background:linear-gradient(135deg,#40101F,#641D32);border-radius:24px;padding:clamp(1.4rem,4vw,3.5rem);overflow:hidden;box-shadow:0 20px 45px #40101F16;}
.hero .eyebrow {color:#E5C8AA;}
.hero h1 {font-family:Georgia,'Times New Roman',serif;font-size:clamp(2rem,5vw,4.4rem);line-height:1.05;color:#FFFFFF;margin:.5rem 0 1.2rem;padding:0;overflow-wrap:anywhere;}
.hero p {color:#F5F0EB;font-size:1.05rem;line-height:1.65;margin:0;max-width:36rem;}
.hero svg {width:100%;height:auto;display:block;}
.tiles {display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:14px;margin:.8rem 0 1.3rem;}
.tiles.three {grid-template-columns:repeat(3,minmax(0,1fr));}
.tiles.two {grid-template-columns:repeat(2,minmax(0,1fr));}
.tile {background:#FFFFFF;border:1px solid #E8DDD5;border-radius:18px;padding:1.35rem;min-width:0;overflow-wrap:anywhere;transition:transform .2s,box-shadow .2s;}
.tile:hover {transform:translateY(-3px);box-shadow:0 10px 25px #40101F0D;}
.tile h3 {font-size:1.07rem;line-height:1.35;margin:.4rem 0 .65rem;padding:0;}
.tile p {color:#65545A;font-size:.93rem;line-height:1.55;margin:0;}
.tile .number {font-size:1.65rem;font-family:Georgia,serif;color:var(--wine);font-weight:600;}
.tile .status {font-size:.83rem;color:#795A48;margin-top:.6rem;}
.tile svg {width:42px;height:42px;display:block;margin:0 0 .6rem;}
.member-photo,.member-fallback {width:96px;height:96px;border-radius:50%;display:block;margin:0 0 .95rem;object-fit:cover;border:3px solid #E7D6C7;box-shadow:0 8px 18px #40101F12;}
.member-fallback {display:flex;align-items:center;justify-content:center;background:linear-gradient(135deg,#B98C65,#641D32);color:#FFFFFF;font-family:Georgia,'Times New Roman',serif;font-size:1.55rem;font-weight:700;letter-spacing:.04em;}
.stButton button {border-radius:12px;min-height:46px;font-weight:600;transition:background .2s,transform .2s;white-space:normal;}
.stButton button:hover {transform:translateY(-1px);}
.stButton button[kind="primary"] {background:var(--wine);color:white;border:1px solid var(--wine);}
.stButton button[kind="primary"]:hover {background:var(--deep);border-color:var(--deep);color:white;}
[data-testid="stFileUploaderDropzone"] {background:white;border:1px dashed #B98C65;border-radius:14px;}
[data-testid="stImage"] img {border-radius:14px;max-height:460px;object-fit:contain;}
.placeholder {padding:2rem;text-align:center;background:#FFFFFF;border:1px dashed #D4B99F;border-radius:14px;color:#65545A;}
.footer {border-top:1px solid #E1D4CA;margin-top:2rem;padding:1.3rem 0;color:#795A48;font-size:.82rem;}
@media(max-width:850px) { .tiles {grid-template-columns:repeat(2,minmax(0,1fr));} .hero {grid-template-columns:1fr;} .hero svg {max-height:250px;} }
@media(max-width:520px) { .block-container {padding:1.8rem 1rem 2rem;} .tiles,.tiles.three,.tiles.two {grid-template-columns:1fr;} .hero {border-radius:16px;} .tile {padding:1.05rem;} }
@media(prefers-reduced-motion:reduce) { .tile,.stButton button {transition:none;} .tile:hover,.stButton button:hover {transform:none;} }
</style>
"""


def background_photo():
    # Put your own JPG in assets/background.jpg, next to app.py's directory.
    path = Path(__file__).resolve().parent / "assets" / "background.jpg"
    try:
        return base64.b64encode(path.read_bytes()).decode("ascii")
    except OSError:
        return ""


def member_photo(index, name):
    folder = Path(__file__).resolve().parent / "assets" / "team"
    for ext in ("jpg", "jpeg", "png", "webp"):
        path = folder / f"member{index}.{ext}"
        if path.exists():
            mime = "jpeg" if ext in ("jpg", "jpeg") else ext
            data = base64.b64encode(path.read_bytes()).decode("ascii")
            return f'<img class="member-photo" src="data:image/{mime};base64,{data}" alt="{escape(name, quote=True)}">'
    parts = [part for part in name.split() if part]
    initials = "".join(part[0] for part in parts[:2]).upper() or "U"
    return f'<div class="member-fallback" aria-label="{escape(name, quote=True)}">{escape(initials)}</div>'

CSS += """
<style>
.block-container {
    background: rgba(245, 240, 235, 0.65);
    border-radius: 24px;
    padding: 2rem;
    margin-top: 25px;
    margin-bottom: 25px;
    box-shadow: 0 8px 32px rgba(64, 16, 31, 0.15);
}

h1, h2, h3 {
    color: #40101F !important;
    font-weight: 700;
}

.stApp p, .stApp label {
    color: #40101F;
}

[data-testid="stCaptionContainer"] p {
    color: #40101F !important;
}

.brand {
    color: #641D32 !important;
}

.hero h1, .hero p {
    color: #FFFFFF !important;
}

@media (max-width: 600px) {
    .block-container {
        padding: 1rem;
        border-radius: 14px;
    }
}
.pretty-section-title {
    font-family: Georgia, 'Times New Roman', serif;
    font-size: 2rem;
    font-weight: 600;
    color: #40101F;
    margin: 1.2rem 0 1rem;
}

.pretty-grid {
    display: grid;
    grid-template-columns: 1fr;
    gap: 14px;
    margin-bottom: 1.5rem;
}

.pretty-card {
    display: flex;
    align-items: flex-start;
    gap: 14px;
    background: rgba(255,255,255,0.92);
    border-radius: 18px;
    padding: 1rem 1.1rem;
    box-shadow: 0 8px 20px rgba(64,16,31,0.08);
}

.issue-card {
    border-left: 6px solid #641D32;
}

.recommend-card {
    border-left: 6px solid #B98C65;
}

.pretty-number {
    min-width: 44px;
    height: 44px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    font-weight: 700;
    font-size: 0.95rem;
    color: white;
    background: #641D32;
    flex-shrink: 0;
}

.recommend-card .pretty-number {
    background: #B98C65;
    color: #40101F;
}

.pretty-card h4 {
    margin: 0 0 0.35rem;
    font-size: 1rem;
    color: #40101F;
}

.pretty-card p {
    margin: 0;
    color: #5B4A50;
    line-height: 1.55;
    font-size: 0.95rem;
}
</style>
"""
CSS += """
<style>
.stButton button[kind="primary"] p {
    color: #FFFFFF !important;
    font-weight: 600;
}
</style>
"""
CSS += """
<style>
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #40101F, #641D32);
}

[data-testid="stSidebar"] p,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] span {
    color: #FFFFFF !important;
}

[data-testid="stSidebar"] [role="radiogroup"] > label {
    padding: 12px;
    border-radius: 10px;
    margin-bottom: 6px;
    transition: background 0.2s;
}

[data-testid="stSidebar"] [role="radiogroup"] > label:hover {
    background: rgba(255,255,255,0.15);
}

[data-testid="stSidebar"] [role="radiogroup"] > label:has(input:checked) {
    background: rgba(185,140,101,0.35);
    border-left: 4px solid #B98C65;
}
</style>
"""
CSS += """
<style>

[data-testid="stToolbar"] {
    visibility: visible !important;
}

.st-key-mobile_nav {
    display: none;
}

@media (max-width: 900px) {

    .st-key-mobile_nav {
        display: block !important;
        background: rgba(255,255,255,0.95);
        border-radius: 16px;
        padding: 12px;
        margin-top: 10px;
        margin-bottom: 12px;
    }

    .st-key-mobile_nav button {
        border-radius: 10px;
        font-size: 13px;
        min-height: 40px;
    }

    .block-container {
        padding-top: 2rem !important;
        padding-left: 1rem !important;
        padding-right: 1rem !important;
    }

}

</style>
"""

def inject_styles():
    st.markdown(CSS, unsafe_allow_html=True)
    photo = background_photo()
    if photo:
        st.markdown(f"""<style>
        .stApp {{
            background: linear-gradient(rgba(245,240,235,0.15), rgba(245,240,235,0.15)),
                        url('data:image/jpeg;base64,{photo}') center / cover no-repeat fixed;
        }}
        .hero {{
            background: linear-gradient(90deg, rgba(64,16,31,.96), rgba(64,16,31,.56)),
                        url('data:image/jpeg;base64,{photo}') center / cover no-repeat;
            grid-template-columns: minmax(0,1fr);
            min-height: 370px;
        }}
        .hero svg {{display:none;}}
        @media(max-width: 600px) {{
            .stApp {{background-attachment:scroll;}}
            .hero {{min-height:310px; background-position:center;}}
        }}
        </style>""", unsafe_allow_html=True)
    # Streamlit 1.45 native upload UI has English defaults. Localize its visible
    # text with CSS; the native browser picker and platform accessibility labels
    # remain controlled by Streamlit/the browser, not this dictionary.
    drop = json.dumps(tr("drop"), ensure_ascii=False)
    browse = json.dumps(tr("browse"), ensure_ascii=False)
    st.markdown(f"""<style>
    [data-testid="stFileUploaderDropzoneInstructions"] > div > span,
    [data-testid="stFileUploaderDropzoneInstructions"] small {{display:none;}}
    [data-testid="stFileUploaderDropzoneInstructions"] > div::before {{content:{drop};font-size:.9rem;color:#40101F;}}
    [data-testid="stFileUploaderDropzone"] button {{font-size:0!important;}}
    [data-testid="stFileUploaderDropzone"] button::after {{content:{browse};font-size:.9rem;}}
    </style>""", unsafe_allow_html=True)


# Original architectural line illustration, built into this file.
def city_art():
    buildings = [(24, 98, 65, 134), (91, 48, 75, 184), (172, 112, 55, 120),
                 (239, 27, 86, 205), (333, 78, 70, 154)]
    parts = ['<svg viewBox="0 0 440 280" role="img" xmlns="http://www.w3.org/2000/svg" aria-label="' + escape(tr("hero_art"), quote=True) + '">',
             '<circle cx="326" cy="65" r="54" fill="#B98C65" opacity=".24"/>',
             '<g fill="none" stroke="#D6B18E" stroke-width=".8" opacity=".42"><path d="M0 232H440 M0 250H440 M0 270H440 M45 280L212 205 M160 280L250 205 M435 280L290 205"/></g>']
    for x, y, w, h in buildings:
        parts.append(f'<path d="M{x} {y}h{w}v{h}h-{w}z" fill="#532134" stroke="#E0BE9E" stroke-width="1.1"/>')
        parts.append(f'<path d="M{x+w} {y}l14 -10v{h}l-14 10z" fill="#40101F" stroke="#C49C78" stroke-width=".8"/>')
        for row in range(0, h-20, 22):
            for col in range(0, w-17, 18):
                opacity = ".75" if (row+col) % 4 == 0 else ".25"
                parts.append(f'<rect x="{x+8+col}" y="{y+12+row}" width="8" height="12" rx="1" fill="#E5C8AA" opacity="{opacity}"/>')
    for x, y in [(15, 218), (80, 225), (165, 230), (228, 223), (340, 228), (415, 224)]:
        parts.append(f'<path d="M{x} {y+19}v-28" stroke="#E2C3A3" stroke-width="1.8"/><circle cx="{x}" cy="{y-17}" r="15" fill="#B98C65"/><circle cx="{x-6}" cy="{y-21}" r="9" fill="#DEC09F" opacity=".6"/>')
    parts.append('<path d="M115 244h35m-30 0v9m25-9v9 M275 245h34m-30 0v9m25-9v9" stroke="#F2D8BA" stroke-width="2" stroke-linecap="round"/></svg>')
    return "".join(parts)


ICONS = {
    "green": '<path d="M21 37V23M21 29l-7-7M21 25l7-7"/><path d="M9 24a8 8 0 0 1-2-15 9 9 0 0 1 15-5 9 9 0 0 1 13 7 8 8 0 0 1-3 15H11"/>',
    "access": '<circle cx="21" cy="6" r="3"/><path d="M21 12v13l12 1 5 10M21 17h12M16 17a13 13 0 1 0 14 15"/>',
    "comfort": '<path d="M8 13v15h28V13M8 21h28M11 28v8m22-8v8M5 28h34M11 13h22"/>',
    "safety": '<path d="M21 4 36 10v10c0 9-6 15-15 20C12 35 6 29 6 20V10zM14 22l5 5 10-11"/>',
}


def icon_svg(key):
    return '<svg viewBox="0 0 44 44" aria-hidden="true" fill="none" stroke="#641D32" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">' + ICONS[key] + '</svg>'


def tile(title, body, top="", status=""):
    return (f'<article class="tile">{top}<h3>{escape(title)}</h3>'
            f'<p>{escape(body)}</p>'
            + (f'<p class="status">{escape(status)}</p>' if status else "") + '</article>')


def tiles(items, kind=""):
    st.markdown(f'<div class="tiles {kind}">{"".join(items)}</div>', unsafe_allow_html=True)


def number(value):
    return f'<div class="number">{escape(str(value))}</div>'


def criteria_cards(results=False):
    tiles([tile(tr(k), tr(k + "_desc"), icon_svg(k), tr("not_evaluated") if results else "")
           for k in CRITERIA])


def header():
    left, right = st.columns([3, 2])

    with left:
        st.markdown(
            '<div class="brand">UrbanScan AI</div>'
            '<div class="eyebrow">ARCHIQueens · АЖиОЗ-25-4</div>',
            unsafe_allow_html=True
        )

    with right:
        st.caption(tr("language"))
        st.radio(
            "KZ / RU / EN",
            LANGUAGES,
            index=LANGUAGES.index(st.session_state.lang),
            key="language_widget",
            horizontal=True,
            label_visibility="collapsed",
            on_change=change_language
        )

    st.markdown("""
    <style>
    [data-testid="stSidebar"] button {
        background: rgba(255,255,255,0.08);
        border: 1px solid rgba(255,255,255,0.2);
        border-radius: 10px;
    }

    [data-testid="stSidebar"] button[kind="primary"] {
        background: #641D32;
        border: 1px solid #B98C65;
    }

    [data-testid="stSidebar"] button p {
        color: #FFFFFF !important;
    }
    </style>
    """, unsafe_allow_html=True)

    st.sidebar.caption(tr("navigation"))

    for page in PAGES:
        st.sidebar.button(
            tr(page),
            key=f"sidebar_btn_{page}",
            type="primary" if st.session_state.page == page else "secondary",
            use_container_width=True,
            on_click=set_page,
            args=(page,)
        )

    with st.container(key="mobile_nav", horizontal=True):
        for page in PAGES:
            st.button(
                tr(page),
                key=f"mobile_btn_{page}",
                type="primary" if st.session_state.page == page else "secondary",
                on_click=set_page,
                args=(page,)
            )

    st.divider()










def home_page():
    st.markdown(f'<section class="hero"><div><div class="eyebrow">{escape(tr("edition"))}</div><h1>{escape(tr("hero_title"))}</h1><p>{escape(tr("hero_text"))}</p></div>{city_art()}</section>', unsafe_allow_html=True)
    st.markdown('<div style="height: 24px;"></div>', unsafe_allow_html=True)
    first, second = st.columns(2)
    with first:
        st.button(tr("cta"), key="home_start", type="primary", use_container_width=True,
                  on_click=set_page, args=("analysis",))
    with second:
        st.button(tr("learn"), key="home_method", use_container_width=True,
                  on_click=set_page, args=("about",))
    st.caption(tr("stage_note"))
    st.header(tr("criteria"))
    st.write(tr("criteria_intro"))
    criteria_cards()
    st.header(tr("how"))
    tiles([tile(tr(f"step{i}"), tr(f"step{i}_desc"), number(f"0{i}")) for i in range(1,4)], "three")


def analysis_page():
    st.title(tr("analysis"))
    st.write(tr("analysis_intro"))
    st.info(tr("stage_note"))
    st.subheader(tr("upload_title"))
    st.caption(tr("upload_hint"))
    upload_key = f"photo_uploader_{st.session_state.upload_version}"
    # Native widget accepts only these extensions; Pillow validates actual bytes.
    st.file_uploader("JPG / JPEG / PNG", type=["jpg", "jpeg", "png"], key=upload_key,
                     label_visibility="collapsed", on_change=on_upload, args=(upload_key,))
    if st.session_state.image_error:
        st.error(tr(st.session_state.image_error))
    st.caption(tr("privacy"))
    st.subheader(tr("preview"))
    if st.session_state.preview_bytes is not None:
        st.image(st.session_state.preview_bytes, use_container_width=True)
        st.success(tr("loaded"))
        st.text(st.session_state.photo_name)
        st.button(tr("clear"), key="remove_photo_button", on_click=remove_photo)
    else:
        st.markdown(f'<div class="placeholder">{escape(tr("no_photo"))}</div>', unsafe_allow_html=True)
    st.subheader(tr("address_title"))
    if "address_widget" not in st.session_state:
        st.session_state.address_widget = st.session_state.address_value
    st.text_input(tr("address"), placeholder=tr("address_hint"), max_chars=250,
                  key="address_widget", on_change=change_address)
    st.caption(tr("address_help"))

    from ai_analysis import render_ai_analysis
    render_ai_analysis(tr, current_input(), tile, tiles, number)

def method_page():
    st.title(tr("method"))
    st.write(tr("method_intro"))
    criteria_cards()
    st.subheader(tr("scale_title"))
    st.write(tr("scale_desc"))
    st.subheader(tr("limits_title"))
    st.warning(tr("limits"))


def about_page():
    st.title(tr("about"))
    st.write(tr("about_intro"))
    tiles([tile(tr("problem_title"), tr("problem")), tile(tr("audience_title"), tr("audience"))], "two")
    st.header(tr("research_title"))
    # Real survey figures reported in KT2, not generated analysis results.
    figures = ("87.5%", "81.3%", "62.5%", "59.4%")
    if st.session_state.lang != "EN":
        figures = tuple(x.replace(".", ",") for x in figures)
    tiles([tile(tr(f"stat{i}"), "", number(value)) for i, value in enumerate(figures, 1)])
    st.caption(tr("research_source"))
    portal.render_about_extra(tr, criteria_cards)

def team_page():
    st.title(tr("team"))
    st.write(tr("team_intro"))
    # Names retain the exact spelling from the team passport (KT1/KT2).
    members = ("Баулығали Альбина Сарсенбекқызы", "Айболат Аружан Асланқызы",
               "Бастаубаева Луара Ербосыновна", "Инирбаева Айсулу Айболатқызы")
    cards = []
    for i, name in enumerate(members, 1):
        top = member_photo(i, name)
        cards.append(tile(name, tr(f"role{i}") + " — " + tr(f"task{i}"), top,
                          tr("captain") if i == 1 else ""))
    tiles(cards, "two")

if st.session_state.page not in PAGES:
    set_page("home")

inject_styles()
header()

{
    "home": home_page,
    "analysis": analysis_page,
    "history": lambda: portal.render_history(tr, set_page),
    "account": lambda: portal.render_account(set_page),
    "about": about_page,
    "team": team_page,
    "support": portal.render_support
}[st.session_state.page]()

st.markdown(f'<div class="footer">UrbanScan AI / ARCHIQueens · {escape(tr("footer"))}</div>', unsafe_allow_html=True)
