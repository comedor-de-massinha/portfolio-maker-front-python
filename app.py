"""
PortfolioMaker — Frontend Streamlit
Ponto de entrada principal: listagem de portfólios + navbar.
"""

import streamlit as st
import api
import auth
from styles import inject_tailwind

st.set_page_config(
    page_title="PortfolioMaker",
    page_icon="💼",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── Inicialização ─────────────────────────────────────────────────────────────
inject_tailwind()
auth.render_auth_loader()   # lê localStorage e injeta token nos query params
auth.init_auth()            # lê query params e popula session_state

# Tenta extrair o e-mail do token JWT (sem verificar assinatura)
if auth.is_logged_in() and not auth.get_user_email():
    try:
        import base64, json as _json
        token = auth.get_token()
        payload_b64 = token.split(".")[1]
        # Adiciona padding se necessário
        payload_b64 += "=" * (-len(payload_b64) % 4)
        payload = _json.loads(base64.urlsafe_b64decode(payload_b64))
        email = payload.get("sub") or payload.get("email") or ""
        st.session_state.user_email = email
    except Exception:
        pass

# Controle de modais e navegação
for key in ["show_login_modal", "show_cadastro_modal", "edit_portfolio"]:
    if key not in st.session_state:
        st.session_state[key] = False
if "view_portfolio" not in st.session_state:
    st.session_state.view_portfolio = None  # username do portfólio a visualizar


# ── Funções auxiliares ────────────────────────────────────────────────────────

def render_portfolio_card(p: dict, user_email: str | None):
    username = p.get("username", "")
    nome = p.get("nome", username)
    breve = p.get("breveDescricao", "")
    habilidades = list(p.get("habilidades") or [])
    foto_url = (p.get("foto") or {}).get("url", "")
    is_owner = bool(user_email and p.get("email") == user_email)

    avatar_html = (
        f"<img src='{foto_url}' class='w-12 h-12 rounded-full object-cover mr-3' />"
        if foto_url
        else (
            f"<div class='w-12 h-12 rounded-full bg-indigo-100 flex items-center "
            f"justify-center mr-3 text-indigo-600 font-bold text-lg'>"
            f"{nome[:1].upper()}</div>"
        )
    )

    skills_html = "".join(
        f"<span class='bg-indigo-50 text-indigo-700 text-xs px-2 py-0.5 rounded-full mr-1 mb-1'>{s}</span>"
        for s in habilidades[:5]
    )

    owner_badge = (
        "<span class='ml-2 bg-green-100 text-green-700 text-xs px-2 py-0.5 rounded-full'>Você</span>"
        if is_owner else ""
    )

    st.markdown(f"""
    <div class="pm-card mb-2">
      <div class="flex items-center mb-2">
        {avatar_html}
        <div>
          <div class="font-semibold text-gray-800">{nome}{owner_badge}</div>
          <div class="text-xs text-gray-400">@{username}</div>
        </div>
      </div>
      <p class="text-sm text-gray-600 mb-3 line-clamp-2">{breve or "&nbsp;"}</p>
      <div class="flex flex-wrap">{skills_html}</div>
    </div>
    """, unsafe_allow_html=True)

    if is_owner:
        btn_col1, btn_col2 = st.columns(2)
        with btn_col1:
            if st.button("Ver portfólio", key=f"view_{username}", use_container_width=True):
                st.session_state.view_portfolio = username
                st.session_state.edit_portfolio = False
                st.rerun()
        with btn_col2:
            if st.button("✏️ Editar", key=f"edit_{username}", use_container_width=True):
                st.session_state.edit_portfolio = True
                st.session_state.view_portfolio = None
                st.rerun()
    else:
        if st.button("Ver portfólio", key=f"view_{username}", use_container_width=True):
            st.session_state.view_portfolio = username
            st.session_state.edit_portfolio = False
            st.rerun()


def render_login_modal():
    with st.form("form_login", clear_on_submit=False):
        st.markdown("### 🔐 Entrar na sua conta")
        email = st.text_input("E-mail", key="login_email")
        senha = st.text_input("Senha", type="password", key="login_senha")
        col1, col2 = st.columns(2)
        with col1:
            submitted = st.form_submit_button("Entrar", use_container_width=True, type="primary")
        with col2:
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
                    msg = str(e)
                    if "401" in msg or "403" in msg:
                        st.error("E-mail ou senha incorretos.")
                    else:
                        st.error(f"Erro ao fazer login: {e}")


def render_cadastro_modal():
    with st.form("form_cadastro", clear_on_submit=False):
        st.markdown("### 📝 Criar conta")
        email = st.text_input("E-mail", key="cad_email")
        senha = st.text_input("Senha (mín. 3 caracteres)", type="password", key="cad_senha")
        col1, col2 = st.columns(2)
        with col1:
            submitted = st.form_submit_button("Cadastrar", use_container_width=True, type="primary")
        with col2:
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


# ── Navbar ────────────────────────────────────────────────────────────────────
st.markdown("""
<div style="background:white;border-bottom:1px solid #e5e7eb;padding:0.75rem 1.5rem;
     display:flex;align-items:center;justify-content:space-between;
     box-shadow:0 1px 3px rgba(0,0,0,0.05);margin-bottom:1.5rem;">
  <span style="font-size:1.5rem;font-weight:700;color:#6366f1;">💼 PortfolioMaker</span>
</div>
""", unsafe_allow_html=True)

nav_cols = st.columns([5, 2, 1, 1])

with nav_cols[1]:
    if auth.is_logged_in():
        email_display = auth.get_user_email() or "Usuário"
        st.markdown(
            f"<div style='padding-top:0.5rem;font-size:0.8rem;color:#6b7280;text-align:right'>"
            f"{email_display}</div>",
            unsafe_allow_html=True,
        )

with nav_cols[2]:
    if auth.is_logged_in():
        if st.button("Meu Portfólio", use_container_width=True):
            st.session_state.edit_portfolio = True
            st.session_state.view_portfolio = None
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
            st.session_state.view_portfolio = None
            st.rerun()
    else:
        if st.button("Cadastrar", use_container_width=True, type="primary"):
            st.session_state.show_cadastro_modal = True
            st.session_state.show_login_modal = False
            st.rerun()

# ── Roteamento ────────────────────────────────────────────────────────────────
if st.session_state.show_login_modal:
    render_login_modal()

elif st.session_state.show_cadastro_modal:
    render_cadastro_modal()

elif st.session_state.edit_portfolio and auth.is_logged_in():
    import pages.edit_portfolio as edit_page
    edit_page.render()

elif st.session_state.view_portfolio:
    import pages.view_portfolio as view_page
    view_page.render(st.session_state.view_portfolio)

else:
    # ── Página inicial: listagem ───────────────────────────────────────────────
    st.markdown(
        "<h1 style='font-size:1.8rem;font-weight:700;color:#1f2937;margin-bottom:0.25rem'>"
        "Portfólios</h1>"
        "<p style='color:#6b7280;margin-bottom:1.5rem'>Descubra profissionais incríveis</p>",
        unsafe_allow_html=True,
    )

    search = st.text_input(
        "",
        placeholder="🔍  Buscar por nome ou username...",
        label_visibility="collapsed",
    )

    with st.spinner("Carregando portfólios..."):
        try:
            portfolios = api.get_portfolios()
        except Exception as e:
            st.error(f"Erro ao carregar portfólios: {e}")
            portfolios = []

    # Filtro local por nome ou username
    if search:
        q = search.lower()
        portfolios = [
            p for p in portfolios
            if q in (p.get("nome") or "").lower()
            or q in (p.get("username") or "").lower()
        ]

    if not portfolios:
        st.markdown(
            "<div style='text-align:center;color:#9ca3af;margin-top:4rem;font-size:1.1rem'>"
            "Nenhum portfólio encontrado.</div>",
            unsafe_allow_html=True,
        )
    else:
        user_email = auth.get_user_email()
        cols = st.columns(3, gap="medium")
        for i, p in enumerate(portfolios):
            with cols[i % 3]:
                render_portfolio_card(p, user_email)
