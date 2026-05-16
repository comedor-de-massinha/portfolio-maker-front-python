"""
Página de criação/edição do portfólio do usuário autenticado.
Carrega os dados existentes (se houver) e permite salvar.
"""

import streamlit as st
import base64
import api
import auth


# ── Helpers de imagem ─────────────────────────────────────────────────────────

def _file_to_imagem_request(uploaded_file, existing: dict | None = None) -> dict | None:
    """Converte UploadedFile para ImagemRequest (base64)."""
    if uploaded_file is not None:
        data = base64.b64encode(uploaded_file.read()).decode("utf-8")
        mime = uploaded_file.type  # ex: image/jpeg
        return {
            "name": uploaded_file.name,
            "data": f"data:{mime};base64,{data}",
        }
    # Mantém imagem existente (sem reenviar dados)
    if existing:
        return {"id": existing.get("id"), "name": existing.get("name"), "data": None}
    return None


def _preview_image(url: str | None, label: str = ""):
    if url:
        st.markdown(
            f"<img src='{url}' style='max-height:120px;border-radius:8px;margin-bottom:0.5rem' />",
            unsafe_allow_html=True,
        )
    elif label:
        st.caption(f"Nenhuma {label} definida.")


# ── Render principal ──────────────────────────────────────────────────────────

def render():
    if st.button("← Voltar", key="back_edit"):
        st.session_state.edit_portfolio = False
        st.rerun()

    st.markdown(
        "<h2 style='font-size:1.5rem;font-weight:700;color:#1f2937;margin-bottom:1rem'>"
        "✏️ Meu Portfólio</h2>",
        unsafe_allow_html=True,
    )

    user_email = auth.get_user_email()
    token = auth.get_token()

    # Carrega portfólio existente
    existing = None
    if user_email:
        try:
            existing = api.get_portfolio_by_email(user_email)
        except Exception:
            existing = None

    # Valores padrão
    def _get(field, default=""):
        return (existing or {}).get(field, default) or default

    # ── Formulário ────────────────────────────────────────────────────────────
    with st.form("form_portfolio", clear_on_submit=False):

        # ── Seção: Informações básicas ────────────────────────────────────────
        st.markdown("#### 👤 Informações básicas")
        col1, col2 = st.columns(2)
        with col1:
            username = st.text_input(
                "Username *",
                value=_get("username"),
                max_chars=20,
                help="Apenas letras, números, espaço, _ e -",
            )
            nome = st.text_input("Nome completo *", value=_get("nome"), max_chars=30)
        with col2:
            localizacao = st.text_input("Localização", value=_get("localizacao"), max_chars=50)
            breve_descricao = st.text_input(
                "Breve descrição", value=_get("breveDescricao"), max_chars=80
            )

        descricao = st.text_area(
            "Sobre você", value=_get("descricao"), max_chars=400, height=120
        )

        # ── Seção: Imagens ────────────────────────────────────────────────────
        st.markdown("---")
        st.markdown("#### 🖼️ Imagens")
        img_col1, img_col2 = st.columns(2)
        with img_col1:
            st.caption("Foto de perfil")
            _preview_image((existing or {}).get("foto", {}) and existing["foto"].get("url"), "foto")
            foto_file = st.file_uploader(
                "Enviar nova foto", type=["jpg", "jpeg", "png", "webp"], key="foto_upload"
            )
        with img_col2:
            st.caption("Imagem de fundo")
            _preview_image(
                (existing or {}).get("background", {}) and existing["background"].get("url"),
                "background",
            )
            bg_file = st.file_uploader(
                "Enviar novo background", type=["jpg", "jpeg", "png", "webp"], key="bg_upload"
            )

        # ── Seção: Habilidades ────────────────────────────────────────────────
        st.markdown("---")
        st.markdown("#### 🛠️ Habilidades")
        st.caption("Separe as habilidades por vírgula. Máx. 15 caracteres cada.")
        habilidades_raw = st.text_input(
            "Habilidades",
            value=", ".join(_get("habilidades", [])),
            label_visibility="collapsed",
            placeholder="Python, React, Docker, ...",
        )

        # ── Seção: Links ──────────────────────────────────────────────────────
        st.markdown("---")
        st.markdown("#### 🔗 Links")
        st.caption("Adicione até 6 links (ex: GitHub, LinkedIn, site pessoal).")

        existing_links = _get("links", [])
        link_rows = []
        for i in range(6):
            lk = existing_links[i] if i < len(existing_links) else {}
            lc1, lc2 = st.columns([1, 3])
            with lc1:
                ln = st.text_input(
                    f"Nome {i+1}", value=lk.get("nome", ""), max_chars=15,
                    key=f"link_nome_{i}", label_visibility="collapsed",
                    placeholder=f"Nome {i+1}",
                )
            with lc2:
                lu = st.text_input(
                    f"URL {i+1}", value=lk.get("url", ""),
                    key=f"link_url_{i}", label_visibility="collapsed",
                    placeholder=f"https://...",
                )
            link_rows.append((ln, lu))

        # ── Seção: Projetos ───────────────────────────────────────────────────
        st.markdown("---")
        st.markdown("#### 📁 Projetos")

        existing_projetos = _get("projetos", [])
        # Garante pelo menos 1 slot vazio
        num_projetos = st.number_input(
            "Quantidade de projetos", min_value=0, max_value=20,
            value=max(len(existing_projetos), 0), step=1,
        )

        projeto_rows = []
        for i in range(int(num_projetos)):
            proj = existing_projetos[i] if i < len(existing_projetos) else {}
            with st.expander(f"Projeto {i+1}: {proj.get('nome', '(novo)')}", expanded=(i == 0 and not proj)):
                pc1, pc2 = st.columns(2)
                with pc1:
                    pnome = st.text_input(
                        "Nome *", value=proj.get("nome", ""), max_chars=40, key=f"p_nome_{i}"
                    )
                    pdesc = st.text_area(
                        "Descrição", value=proj.get("descricao", ""), max_chars=400,
                        height=80, key=f"p_desc_{i}"
                    )
                    ptechs = st.text_input(
                        "Tecnologias (vírgula)", value=", ".join(proj.get("tecnologias") or []),
                        key=f"p_techs_{i}", placeholder="React, Node.js, ..."
                    )
                with pc2:
                    plink = st.text_input(
                        "Link do projeto", value=proj.get("linkDoProjeto", ""), key=f"p_link_{i}"
                    )
                    prepo = st.text_input(
                        "Link do repositório", value=proj.get("linkDoRepositorio", ""), key=f"p_repo_{i}"
                    )
                    pyt = st.text_input(
                        "Link YouTube", value=proj.get("linkYoutube", ""), key=f"p_yt_{i}"
                    )
                projeto_rows.append({
                    "ordem": i + 1,
                    "nome": pnome,
                    "descricao": pdesc,
                    "linkDoProjeto": plink,
                    "linkDoRepositorio": prepo,
                    "linkYoutube": pyt,
                    "tecnologias": ptechs,
                    "imagem": proj.get("imagem"),  # mantém imagem existente
                })

        # ── Submit ────────────────────────────────────────────────────────────
        st.markdown("---")
        submitted = st.form_submit_button("💾 Salvar portfólio", type="primary", use_container_width=True)

        if submitted:
            # Validações
            errors = []
            if not username.strip():
                errors.append("Username é obrigatório.")
            if not nome.strip():
                errors.append("Nome é obrigatório.")
            for proj in projeto_rows:
                if not proj["nome"].strip():
                    errors.append(f"Projeto {proj['ordem']}: nome é obrigatório.")

            if errors:
                for err in errors:
                    st.error(err)
            else:
                # Monta payload
                habilidades_list = [
                    h.strip()[:15] for h in habilidades_raw.split(",") if h.strip()
                ]

                links_list = [
                    {"nome": ln.strip(), "url": lu.strip()}
                    for ln, lu in link_rows
                    if ln.strip() and lu.strip()
                ]

                projetos_list = []
                for proj in projeto_rows:
                    techs = [t.strip()[:15] for t in proj["tecnologias"].split(",") if t.strip()]
                    projetos_list.append({
                        "ordem": proj["ordem"],
                        "nome": proj["nome"].strip(),
                        "descricao": proj["descricao"].strip(),
                        "linkDoProjeto": proj["linkDoProjeto"].strip() or None,
                        "linkDoRepositorio": proj["linkDoRepositorio"].strip() or None,
                        "linkYoutube": proj["linkYoutube"].strip() or None,
                        "tecnologias": techs,
                        "imagem": proj["imagem"],
                    })

                foto_req = _file_to_imagem_request(foto_file, (existing or {}).get("foto"))
                bg_req = _file_to_imagem_request(bg_file, (existing or {}).get("background"))

                payload = {
                    "username": username.strip(),
                    "nome": nome.strip(),
                    "breveDescricao": breve_descricao.strip(),
                    "descricao": descricao.strip(),
                    "localizacao": localizacao.strip(),
                    "habilidades": habilidades_list,
                    "links": links_list,
                    "projetos": projetos_list,
                    "foto": foto_req,
                    "background": bg_req,
                }

                # Remove campos None para não poluir o payload
                payload = {k: v for k, v in payload.items() if v is not None}

                with st.spinner("Salvando..."):
                    try:
                        api.save_portfolio(payload, token)
                        st.success("Portfólio salvo com sucesso!")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Erro ao salvar: {e}")
