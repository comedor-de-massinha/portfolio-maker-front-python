"""
Gerenciamento de autenticação.
Persistência via cookies: st.context.cookies para leitura,
components.html para escrita (iframe same-origin).

O tema (pm_theme) é gerenciado 100% por JS em styles.py.
"""

import json
import streamlit as st
import streamlit.components.v1 as components

_COOKIE_TOKEN = "pm_jwt"
_COOKIE_EMAIL = "pm_email"
_MAX_AGE      = 30 * 24 * 3600


def _set_cookie_js(name: str, value: str) -> None:
    components.html(
        f"<script>document.cookie = {json.dumps(name)} + '=' + {json.dumps(value)}"
        f" + '; max-age={_MAX_AGE}; path=/; SameSite=Lax';</script>",
        height=0,
    )


def _delete_cookie_js(name: str) -> None:
    components.html(
        f"<script>document.cookie = {json.dumps(name)} + '=; max-age=0; path=/; SameSite=Lax';</script>",
        height=0,
    )


def init_auth() -> None:
    """Restaura token do cookie para session_state. Sobrevive a F5."""
    if "token" not in st.session_state:
        st.session_state.token = None
    if "user_email" not in st.session_state:
        st.session_state.user_email = None

    if st.session_state.token:
        return

    try:
        cookies = dict(st.context.cookies)
        token = cookies.get(_COOKIE_TOKEN, "")
        email = cookies.get(_COOKIE_EMAIL, "")
    except Exception:
        token, email = "", ""

    if token:
        st.session_state.token = token
        st.session_state.user_email = email


def set_token(token: str, email: str) -> None:
    st.session_state.token = token
    st.session_state.user_email = email
    _set_cookie_js(_COOKIE_TOKEN, token)
    _set_cookie_js(_COOKIE_EMAIL, email)


def clear_token() -> None:
    st.session_state.token = None
    st.session_state.user_email = None
    _delete_cookie_js(_COOKIE_TOKEN)
    _delete_cookie_js(_COOKIE_EMAIL)


def is_logged_in() -> bool:
    return bool(st.session_state.get("token"))


def get_token() -> str | None:
    return st.session_state.get("token")


def get_user_email() -> str | None:
    return st.session_state.get("user_email")


def render_auth_loader() -> None:
    pass
