"""Clickable account-section cards; replaces a section selectbox only."""
import re
import streamlit as st

ICONS = (
    ('manage_accounts', ('profile', 'original', 'профиль', 'аккаунт', 'account &')),
    ('folder_open', ('project', 'жоба', 'проект')),
    ('collections', ('visual', 'визуал')),
    ('emoji_events', ('achievement', 'badge', 'жетістік', 'достижен')),
    ('edit_note', ('note', 'notebook', 'блокнот', 'заметк')),
    ('forum', ('chat_history', 'chat', 'architect', 'чат')),
    ('history', ('history', 'analysis', 'талдау', 'анализ', 'истори')),
    ('support_agent', ('support', 'қолдау', 'поддерж')),
    ('favorite', ('favorite', 'таңдаулы', 'избран')),
    ('description', ('report', 'есеп', 'отчёт', 'отчет')),
    ('bar_chart', ('stat', 'статист')),
    ('notifications', ('notification', 'хабарландыру', 'уведом')),
    ('settings', ('settings', 'баптау', 'настрой')),
)


def _icon(value, text):
    value = str(value).casefold()
    text = str(text).casefold()
    # Prefer the option's internal key over a translated label.
    for candidate in (value, text):
        for icon, words in ICONS:
            if any(word in candidate for word in words):
                return icon
    return 'apps'


CSS = '''<style>
/* Only personal-account cards, not the main menu. */
.stMain [class*="st-key-account_cards_panel_"] [data-testid="stButton"] button {
    width:100%!important; min-height:144px!important; height:auto!important;
    background:var(--f-card,#fff)!important;
    color:var(--f-text,#40101F)!important;
    border:1px solid var(--f-border,#e8dfe1)!important;
    border-radius:20px!important; padding:22px 24px!important;
    display:flex!important; flex-direction:column!important;
    align-items:flex-start!important; justify-content:flex-start!important;
    text-align:left!important; white-space:normal!important;
    box-shadow:0 3px 14px #40101F0a!important;
}
/* Streamlit 1.52 nests icon and text in DynamicButtonLabel. */
.stMain [class*="st-key-account_cards_panel_"] [data-testid="stButton"] button > div,
.stMain [class*="st-key-account_cards_panel_"] [data-testid="stButton"] button [data-has-shortcut] {
    display:flex!important; flex-direction:column!important;
    align-items:flex-start!important; justify-content:flex-start!important;
    gap:12px!important; width:100%!important; min-width:0!important;
    max-width:100%!important; white-space:normal!important;
    overflow:visible!important; text-align:left!important;
}
.stMain [class*="st-key-account_cards_panel_"] [data-testid="stButton"] button [data-testid="stMarkdownContainer"] {
    width:100%!important; min-width:0!important;
    white-space:normal!important; text-align:left!important;
}
.stMain [class*="st-key-account_cards_panel_"] [data-testid="stButton"] button p {
    font-size:1.15rem!important; font-weight:650!important;
    line-height:1.35!important; text-align:left!important;
    margin:0!important; padding:0!important;
    color:var(--f-text,#40101F)!important; white-space:normal!important;
    overflow-wrap:anywhere!important; text-overflow:clip!important;
}
.stMain [class*="st-key-account_cards_panel_"] [data-testid="stButton"] button [data-testid="stIconMaterial"],
.stMain [class*="st-key-account_cards_panel_"] [data-testid="stButton"] button .material-symbols-rounded,
.stMain [class*="st-key-account_cards_panel_"] [data-testid="stButton"] button [data-has-shortcut] > span:first-child {
    font-size:34px!important; color:var(--f-primary,#641D32)!important;
    line-height:1!important; width:auto!important; height:auto!important;
    flex-shrink:0!important; white-space:nowrap!important;
}
.stMain [class*="st-key-account_cards_panel_"] [data-testid="stButton"] button:hover,
.stMain [class*="st-key-account_cards_panel_"] [data-testid="stButton"] button[kind="primary"] {
    border-color:var(--f-primary,#641D32)!important;
    background:var(--f-card,#fff)!important;
    color:var(--f-text,#40101F)!important;
    box-shadow:0 0 0 1px var(--f-primary,#641D32)!important;
}
@media(max-width:700px){
    .stMain [class*="st-key-account_cards_panel_"] [data-testid="stHorizontalBlock"] {
        flex-direction:row!important; flex-wrap:nowrap!important; gap:10px!important;
    }
    .stMain [class*="st-key-account_cards_panel_"] [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {
        flex:1 1 0!important; width:0!important; min-width:0!important;
    }
    .stMain [class*="st-key-account_cards_panel_"] [data-testid="stButton"] button {
        padding:14px!important; min-height:132px!important;
    }
    .stMain [class*="st-key-account_cards_panel_"] [data-testid="stButton"] button p {
        font-size:.94rem!important;
    }
}
</style>'''


def account_cards(label, options, index=0, format_func=str, key=None,
                  help=None, on_change=None, args=None, kwargs=None, *,
                  disabled=False, label_visibility='collapsed',
                  horizontal=False, **unused):
    """Return exactly the original option value, not its display label."""
    values = list(options)
    if not values:
        return None
    state_key = str(key or 'account_card_selection')
    safe = re.sub(r'[^a-zA-Z0-9_]', '_', state_key)
    if st.session_state.get(state_key) not in values:
        st.session_state[state_key] = values[index if isinstance(index,int) and 0 <= index < len(values) else 0]

    def choose(value):
        st.session_state[state_key] = value
        if on_change:
            on_change(*(args or ()), **(kwargs or {}))

    st.markdown(CSS, unsafe_allow_html=True)
    with st.container(key='account_cards_panel_'+safe):
        for start in range(0, len(values), 2):
            cols = st.columns(2, gap='small')
            for offset, value in enumerate(values[start:start+2]):
                title = str(format_func(value))
                with cols[offset]:
                    # Nested container keeps the button label wrapping normally.
                    with st.container():
                        st.button(title, icon=':material/'+_icon(value,title)+':',
                                  key=f'account_card_{safe}_{start+offset}',
                                  type='primary' if st.session_state[state_key]==value else 'secondary',
                                  use_container_width=True, disabled=disabled,
                                  on_click=choose, args=(value,))
    return st.session_state[state_key]
