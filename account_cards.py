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
[class*="st-key-account_cards_panel_"] [data-testid="stButton"] button {
    width:100%!important; min-height:124px!important; height:auto!important;
    background:var(--f-card,#fff)!important;
    color:var(--f-text,#40101F)!important;
    border:1px solid var(--f-border,#e8dfe1)!important;
    border-radius:20px!important; padding:18px!important;
    display:flex!important; flex-direction:column!important;
    align-items:flex-start!important; justify-content:center!important;
    text-align:left!important; gap:10px!important;
    white-space:normal!important; box-shadow:0 3px 14px #17102d0a!important;
    transition:border-color .15s,box-shadow .15s!important;
}
[class*="st-key-account_cards_panel_"] [data-testid="stButton"] button > div {
    white-space:normal!important; max-width:100%!important;
    text-align:left!important; overflow:visible!important;
}
[class*="st-key-account_cards_panel_"] [data-testid="stButton"] button p {
    font-size:1.02rem!important; font-weight:650!important;
    text-align:left!important; line-height:1.4!important;
    color:inherit!important; white-space:normal!important;
    overflow-wrap:anywhere!important;
}
[class*="st-key-account_cards_panel_"] [data-testid="stButton"] button [data-testid="stIconMaterial"],
[class*="st-key-account_cards_panel_"] [data-testid="stButton"] button .material-symbols-rounded {
    font-size:32px!important; color:var(--f-primary,#641D32)!important;
    line-height:1!important;
}
[class*="st-key-account_cards_panel_"] [data-testid="stButton"] button:hover,
[class*="st-key-account_cards_panel_"] [data-testid="stButton"] button[kind="primary"] {
    border:2px solid var(--f-primary,#641D32)!important;
    background:var(--f-card,#fff)!important;
    color:var(--f-text,#40101F)!important;
    box-shadow:0 0 0 2px color-mix(in srgb,var(--f-primary,#641D32) 12%,transparent)!important;
}
@media(max-width:700px){
    [class*="st-key-account_cards_panel_"] [data-testid="stHorizontalBlock"] {
        flex-direction:row!important; flex-wrap:nowrap!important; gap:10px!important;
    }
    [class*="st-key-account_cards_panel_"] [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {
        flex:1 1 0!important; width:0!important; min-width:0!important;
    }
    [class*="st-key-account_cards_panel_"] [data-testid="stButton"] button {
        padding:12px!important; min-height:116px!important;
    }
    [class*="st-key-account_cards_panel_"] [data-testid="stButton"] button p {
        font-size:.86rem!important;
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
