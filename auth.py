"""
Gerenciamento de autenticação.

Estratégia:
- Durante a sessão ativa: token fica em st.session_state (memória).
- Persistência entre sessões: token salvo em localStorage via JS.
  No primeiro carregamento, um componente HTML lê o localStorage e
  redireciona para /?_pm_token=...&_pm_email=... para que o Python
  consiga ler os valores via st.query_params.
"""

import streamlit as st
import streamlit.components.v1 as components

_LS_KEY_TOKEN = "pm_jwt"
_LS_KEY_EMAIL = "pm_email"


def render_auth_loader() -> None:
    """
    Deve ser chamado UMA VEZ no topo do app, antes de qualquer conteúdo.
    Injeta JS que, se houver token no localStorage e a URL não tiver
    o parâmetro ainda, redireciona adicionando os params.
    """
    components.html(
        f"""
        <script>
          (function() {{
            var token = localStorage.getItem('{_LS_KEY_TOKEN}') || '';
            var email = localStorage.getItem('{_LS_KEY_EMAIL}') || '';
            var url = new URL(window.parent.location.href);
            // Só redireciona se tiver token salvo e ainda não estiver na URL
            if (token && !url.searchParams.get('_pm_token')) {{
              url.searchParams.set('_pm_token', token);
              url.searchParams.set('_pm_email', email);
              window.parent.location.replace(url.toString());
            }}
          }})();
        </script>
        """,
        height=0,
    )


def save_to_storage(token: str, email: str) -> None:
    """Salva JWT e email no localStorage do navegador."""
    safe_token = token.replace("'", "\\'")
    safe_email = email.replace("'", "\\'")
    components.html(
        f"""
        <script>
          localStorage.setItem('{_LS_KEY_TOKEN}', '{safe_token}');
          localStorage.setItem('{_LS_KEY_EMAIL}', '{safe_email}');
        </script>
        """,
        height=0,
    )


def clear_from_storage() -> None:
    """Remove JWT e email do localStorage."""
    components.html(
        f"""
        <script>
          localStorage.removeItem('{_LS_KEY_TOKEN}');
          localStorage.removeItem('{_LS_KEY_EMAIL}');
          // Limpa query params da URL também
          var url = new URL(window.parent.location.href);
          url.searchParams.delete('_pm_token');
          url.searchParams.delete('_pm_email');
          window.parent.history.replaceState({{}}, '', url.toString());
        </script>
        """,
        height=0,
    )


def init_auth() -> None:
    """
    Inicializa session_state lendo query params injetados pelo JS.
    Deve ser chamado após render_auth_loader().
    """
    if "token" not in st.session_state:
        st.session_state.token = None
    if "user_email" not in st.session_state:
        st.session_state.user_email = None

    # Lê token dos query params (colocados pelo JS do localStorage)
    if not st.session_state.token:
        token = st.query_params.get("_pm_token", "")
        email = st.query_params.get("_pm_email", "")
        if token:
            st.session_state.token = token
            st.session_state.user_email = email
            # Remove os params da URL para não ficarem visíveis
            st.query_params.clear()


def set_token(token: str, email: str) -> None:
    st.session_state.token = token
    st.session_state.user_email = email
    save_to_storage(token, email)


def clear_token() -> None:
    st.session_state.token = None
    st.session_state.user_email = None
    clear_from_storage()


def is_logged_in() -> bool:
    return bool(st.session_state.get("token"))


def get_token() -> str | None:
    return st.session_state.get("token")


def get_user_email() -> str | None:
    return st.session_state.get("user_email")
