"""
PortfolioMaker — Frontend Streamlit
"""

import html as _html
import streamlit as st
import api
import auth
from styles import inject_styles, theme_toggle


def _e(text) -> str:
    return _html.escape(str(text or ""))


def _safe_url(url) -> str:
    u = str(url or "").strip()
    return u if u.startswith(("http://", "https://")) else ""


st.set_page_config(
    page_title="PortfolioMaker",
    page_icon="💼",
    layout="wide",
    initial_sidebar_state="collapsed",
)

inject_styles()
auth.init_auth()

# Extrai e-mail do JWT se ainda não tiver
if auth.is_logged_in() and not auth.get_user_email():
    try:
        import base64 as _b64, json as _json
        _tok = auth.get_token()
        _part = _tok.split(".")[1]
        _part += "=" * (-len(_part) % 4)
        _payload = _json.loads(_b64.urlsafe_b64decode(_part))
        st.session_state.user_email = _payload.get("sub") or _payload.get("email") or ""
    except Exception:
        pass

for _k in ["show_login_modal", "show_cadastro_modal", "edit_portfolio"]:
    if _k not in st.session_state:
        st.session_state[_k] = False

_qp_username = st.query_params.get("username", "")


# ── Funções ───────────────────────────────────────────────────────────────────

def render_login_modal():
    with st.form("form_login"):
        st.markdown("### 🔐 Entrar na sua conta")
        email = st.text_input("E-mail", key="login_email")
        senha = st.text_input("Senha", type="password", key="login_senha")
        c1, c2 = st.columns(2)
        with c1:
            submitted = st.form_submit_button("Entrar", use_container_width=True, type="primary")
        with c2:
            cancelled = st.form_submit_button("Cancelar", use_container_width=True)
        if cancelled:
            st.session_state.show_login_modal = False
            st.rerun()
        if submitted:
            if not email or not senha:
                st.error("Preencha e-mail e senha.")
            else:
                try:
                    result = api.login(email, senha)
                    token = result.get("token")
                    if token:
                        auth.set_token(token, email)
                        st.session_state.show_login_modal = False
                        st.rerun()
                    else:
                        st.error("Resposta inválida do servidor.")
                except Exception as e:
                    st.error("E-mail ou senha incorretos." if "401" in str(e) or "403" in str(e) else f"Erro: {e}")


def render_cadastro_modal():
    with st.form("form_cadastro"):
        st.markdown("### 📝 Criar conta")
        email = st.text_input("E-mail", key="cad_email")
        senha = st.text_input("Senha (mín. 3 caracteres)", type="password", key="cad_senha")
        c1, c2 = st.columns(2)
        with c1:
            submitted = st.form_submit_button("Cadastrar", use_container_width=True, type="primary")
        with c2:
            cancelled = st.form_submit_button("Cancelar", use_container_width=True)
        if cancelled:
            st.session_state.show_cadastro_modal = False
            st.rerun()
        if submitted:
            if not email or not senha:
                st.error("Preencha e-mail e senha.")
            elif len(senha) < 3:
                st.error("A senha deve ter pelo menos 3 caracteres.")
            else:
                try:
                    result = api.cadastro(email, senha)
                    token = result.get("token")
                    if token:
                        auth.set_token(token, email)
                        st.session_state.show_cadastro_modal = False
                        st.rerun()
                    else:
                        st.error("Resposta inválida do servidor.")
                except Exception as e:
                    st.error(f"Erro ao cadastrar: {e}")


def render_card(p: dict, user_email: str | None):
    username    = p.get("username", "")
    nome        = p.get("nome", username) or username
    breve       = p.get("breveDescricao", "") or ""
    habilidades = list(p.get("habilidades") or [])
    foto_url    = _safe_url((p.get("foto") or {}).get("url", ""))
    is_owner    = bool(user_email and p.get("email") == user_email)

    avatar = (
        f"<img src='{foto_url}' style='width:48px;height:48px;border-radius:50%;"
        f"object-fit:cover;margin-right:0.75rem;flex-shrink:0'/>"
        if foto_url else
        f"<div style='width:48px;height:48px;border-radius:50%;"
        f"background:var(--primary-bg);display:flex;align-items:center;"
        f"justify-content:center;font-weight:700;font-size:1.2rem;"
        f"color:var(--primary);margin-right:0.75rem;flex-shrink:0'>"
        f"{_e(nome[:1].upper())}</div>"
    )

    badge = (
        "<span style='background:var(--badge-bg);color:var(--badge-fg);"
        "font-size:0.7rem;padding:0.15rem 0.5rem;border-radius:999px;"
        "margin-left:0.5rem'>Você</span>"
        if is_owner else ""
    )

    skills = "".join(
        f"<span style='background:var(--skill-bg);color:var(--skill-fg);"
        f"font-size:0.75rem;padding:0.2rem 0.6rem;border-radius:999px;"
        f"margin-right:0.3rem;margin-bottom:0.3rem;display:inline-block'>"
        f"{_e(s)}</span>"
        for s in habilidades[:5]
    )

    st.html(f"""
<div style="background:var(--card-bg);border:1px solid var(--border);
     border-radius:12px;padding:1.25rem;margin-bottom:0.5rem">
  <div style="display:flex;align-items:center;margin-bottom:0.5rem">
    {avatar}
    <div style="min-width:0">
      <div style="font-weight:600;color:var(--text);white-space:nowrap;
           overflow:hidden;text-overflow:ellipsis">{_e(nome)}{badge}</div>
      <div style="font-size:0.8rem;color:var(--text-faint)">@{_e(username)}</div>
    </div>
  </div>
  <p style="font-size:0.875rem;color:var(--text-muted);margin:0 0 0.75rem 0;
     min-height:1.2rem;overflow:hidden;display:-webkit-box;
     -webkit-line-clamp:2;-webkit-box-orient:vertical">{_e(breve)}</p>
  <div style="display:flex;flex-wrap:wrap">{skills}</div>
</div>
""")

    if is_owner:
        b1, b2 = st.columns(2)
        with b1:
            if st.button("Ver portfólio", key=f"view_{username}", use_container_width=True):
                st.query_params["username"] = username
                st.session_state.edit_portfolio = False
                st.rerun()
        with b2:
            if st.button("✏️ Editar", key=f"edit_{username}", use_container_width=True):
                st.session_state.edit_portfolio = True
                st.query_params.clear()
                st.rerun()
    else:
        if st.button("Ver portfólio", key=f"view_{username}", use_container_width=True):
            st.query_params["username"] = username
            st.rerun()


def render_listagem():
    st.markdown(
        "<h1 style='color:var(--text);font-size:1.8rem;font-weight:700;"
        "margin-bottom:0.25rem'>Portfólios</h1>"
        "<p style='color:var(--text-muted);margin-bottom:1rem'>"
        "Descubra profissionais incríveis</p>",
        unsafe_allow_html=True,
    )

    search = st.text_input(
        "Buscar portfólios",
        placeholder="🔍  Buscar por nome ou username...",
        label_visibility="collapsed",
        key="search_input",
    )

    with st.spinner("Carregando portfólios..."):
        try:
            portfolios = api.get_portfolios()
        except Exception as e:
            st.error(f"Erro ao carregar portfólios: {e}")
            portfolios = []

    if search:
        q = search.lower()
        portfolios = [
            p for p in portfolios
            if q in (p.get("nome") or "").lower()
            or q in (p.get("username") or "").lower()
        ]

    if not portfolios:
        st.info("Nenhum portfólio encontrado.")
        return

    user_email = auth.get_user_email()
    cols = st.columns(3, gap="medium")
    for i, p in enumerate(portfolios):
        with cols[i % 3]:
            render_card(p, user_email)


# ── Navbar ────────────────────────────────────────────────────────────────────
st.markdown(
    "<div style='font-size:1.5rem;font-weight:700;color:var(--primary);"
    "margin-bottom:0.5rem'>💼 PortfolioMaker</div>",
    unsafe_allow_html=True,
)
st.divider()

nav_cols = st.columns([5, 2, 1, 1, 1])
with nav_cols[1]:
    if auth.is_logged_in():
        st.caption(auth.get_user_email() or "Usuário")
with nav_cols[2]:
    if auth.is_logged_in():
        if st.button("Meu Portfólio", use_container_width=True):
            st.session_state.edit_portfolio = True
            st.session_state.show_login_modal = False
            st.session_state.show_cadastro_modal = False
            st.query_params.clear()
            st.rerun()
    else:
        if st.button("Entrar", use_container_width=True):
            st.session_state.show_login_modal = True
            st.session_state.show_cadastro_modal = False
            st.rerun()
with nav_cols[3]:
    if auth.is_logged_in():
        if st.button("Sair", use_container_width=True):
            auth.clear_token()
            st.session_state.edit_portfolio = False
            st.query_params.clear()
            st.rerun()
    else:
        if st.button("Cadastrar", use_container_width=True, type="primary"):
            st.session_state.show_cadastro_modal = True
            st.session_state.show_login_modal = False
            st.rerun()
with nav_cols[4]:
    theme_toggle()

st.markdown("<div style='margin-bottom:1rem'></div>", unsafe_allow_html=True)

# ── Roteamento ────────────────────────────────────────────────────────────────
if st.session_state.show_login_modal:
    render_login_modal()
elif st.session_state.show_cadastro_modal:
    render_cadastro_modal()
elif st.session_state.edit_portfolio and auth.is_logged_in():
    import pages.edit_portfolio as edit_page
    edit_page.render()
elif _qp_username:
    import pages.view_portfolio as view_page
    view_page.render(_qp_username)
else:
    render_listagem()
