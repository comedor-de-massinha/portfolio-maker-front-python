"""
Página de criação/edição do portfólio do usuário autenticado.

Comportamentos:
- Foto/background: se não enviar novo arquivo, faz download da URL existente
  e reenvia como base64 — o backend sempre recebe data preenchido.
- Habilidades: lista dinâmica com botão + e × por item.
- Projetos: carrossel (um projeto por vez) com < > para navegar, + para adicionar, × para remover.
- Tecnologias do projeto: mesma lógica de habilidades (+ e ×).
- Ao salvar com sucesso: vai para a visualização do próprio portfólio.
"""

import streamlit as st
import base64
import requests as _requests
import api
import auth


# ── Helpers de imagem ─────────────────────────────────────────────────────────

def _file_to_b64(uploaded_file) -> dict | None:
    """Converte UploadedFile → ImagemRequest com data base64."""
    if uploaded_file is None:
        return None
    raw = uploaded_file.read()
    b64 = base64.b64encode(raw).decode("utf-8")
    mime = uploaded_file.type
    return {"name": uploaded_file.name, "data": f"data:{mime};base64,{b64}"}


def _url_to_b64(existing_img: dict | None) -> dict | None:
    """
    Faz download da imagem existente pela URL e reenvia como base64.
    Isso garante que o backend sempre recebe 'data' preenchido,
    evitando que a imagem seja deletada no update.
    """
    if not existing_img:
        return None
    url = existing_img.get("url", "")
    name = existing_img.get("name", "image")
    if not url or not url.startswith(("http://", "https://")):
        return None
    try:
        resp = _requests.get(url, timeout=15)
        resp.raise_for_status()
        raw = resp.content
        # Detecta mime pelo Content-Type ou pelo nome do arquivo
        mime = resp.headers.get("Content-Type", "image/jpeg").split(";")[0].strip()
        b64 = base64.b64encode(raw).decode("utf-8")
        return {"name": name, "data": f"data:{mime};base64,{b64}"}
    except Exception:
        return None


def _init_state(existing: dict | None):
    """Inicializa session_state com os dados do portfólio existente (só na primeira vez)."""
    if st.session_state.get("edit_loaded"):
        return

    ex = existing or {}

    # Habilidades: lista de strings
    st.session_state.edit_habilidades = list(ex.get("habilidades") or [])

    # Projetos: lista de dicts
    raw_projs = sorted(ex.get("projetos") or [], key=lambda x: x.get("ordem", 0))
    projs = []
    for p in raw_projs:
        projs.append({
            "nome": p.get("nome", ""),
            "descricao": p.get("descricao", ""),
            "linkDoProjeto": p.get("linkDoProjeto", "") or "",
            "linkDoRepositorio": p.get("linkDoRepositorio", "") or "",
            "linkYoutube": p.get("linkYoutube", "") or "",
            "tecnologias": list(p.get("tecnologias") or []),
            "imagem": p.get("imagem"),  # mantém referência da imagem existente
        })
    st.session_state.edit_projetos = projs
    st.session_state.edit_proj_idx = 0  # índice do projeto no carrossel

    st.session_state.edit_loaded = True


def _reset_state():
    for k in ["edit_loaded", "edit_habilidades", "edit_projetos", "edit_proj_idx"]:
        st.session_state.pop(k, None)


# ── Componente: lista dinâmica de tags ────────────────────────────────────────

def _tag_list(state_key: str, label: str, max_chars: int = 15, max_items: int = 20):
    """
    Renderiza uma lista de inputs com botão × para remover e botão + para adicionar.
    Modifica diretamente st.session_state[state_key] (lista de strings).
    """
    items: list = st.session_state[state_key]

    to_remove = None
    for i, item in enumerate(items):
        c1, c2 = st.columns([10, 1])
        with c1:
            new_val = st.text_input(
                f"{label} {i+1}",
                value=item,
                max_chars=max_chars,
                key=f"{state_key}_{i}",
                label_visibility="collapsed",
            )
            items[i] = new_val
        with c2:
            if st.button("×", key=f"{state_key}_del_{i}", help="Remover"):
                to_remove = i

    if to_remove is not None:
        items.pop(to_remove)
        st.rerun()

    if len(items) < max_items:
        if st.button(f"+ Adicionar {label.lower()}", key=f"{state_key}_add"):
            items.append("")
            st.rerun()


# ── Render principal ──────────────────────────────────────────────────────────

def render():
    # Botão voltar
    if st.button("← Voltar", key="back_edit"):
        _reset_state()
        st.session_state.edit_portfolio = False
        st.rerun()

    st.markdown(
        "<h2 style='font-size:1.5rem;font-weight:700;color:#1f2937;margin-bottom:1rem'>"
        "✏️ Meu Portfólio</h2>",
        unsafe_allow_html=True,
    )

    user_email = auth.get_user_email()
    token = auth.get_token()

    # Carrega portfólio existente (uma vez por sessão de edição)
    if not st.session_state.get("edit_loaded"):
        existing = None
        if user_email:
            try:
                existing = api.get_portfolio_by_email(user_email)
            except Exception:
                existing = None
        _init_state(existing)
        # Guarda referência das imagens existentes para reenvio
        st.session_state.edit_existing_foto = (existing or {}).get("foto")
        st.session_state.edit_existing_bg   = (existing or {}).get("background")
        st.session_state.edit_existing_data = existing  # dados completos para pré-preencher campos

    existing = st.session_state.get("edit_existing_data") or {}

    def _get(field, default=""):
        return existing.get(field, default) or default

    # ── Informações básicas ───────────────────────────────────────────────────
    st.markdown("#### 👤 Informações básicas")
    c1, c2 = st.columns(2)
    with c1:
        username = st.text_input("Username *", value=_get("username"), max_chars=20,
                                  help="Apenas letras, números, espaço, _ e -", key="edit_username")
        nome = st.text_input("Nome completo *", value=_get("nome"), max_chars=30, key="edit_nome")
    with c2:
        localizacao = st.text_input("Localização", value=_get("localizacao"), max_chars=50, key="edit_loc")
        breve = st.text_input("Breve descrição", value=_get("breveDescricao"), max_chars=80, key="edit_breve")

    descricao = st.text_area("Sobre você", value=_get("descricao"), max_chars=400, height=120, key="edit_desc")

    # ── Imagens ───────────────────────────────────────────────────────────────
    st.markdown("---")
    st.markdown("#### 🖼️ Imagens")
    ic1, ic2 = st.columns(2)
    with ic1:
        st.caption("Foto de perfil")
        foto_url = (st.session_state.edit_existing_foto or {}).get("url", "")
        if foto_url:
            st.markdown(f"<img src='{foto_url}' style='height:80px;border-radius:50%;margin-bottom:0.5rem'/>", unsafe_allow_html=True)
        foto_file = st.file_uploader(
            "Nova foto", type=["jpg","jpeg","png","webp"],
            key="foto_up", accept_multiple_files=False,
        )
    with ic2:
        st.caption("Imagem de fundo")
        bg_url = (st.session_state.edit_existing_bg or {}).get("url", "")
        if bg_url:
            st.markdown(f"<img src='{bg_url}' style='height:80px;border-radius:8px;margin-bottom:0.5rem;width:100%;object-fit:cover'/>", unsafe_allow_html=True)
        bg_file = st.file_uploader(
            "Novo background", type=["jpg","jpeg","png","webp"],
            key="bg_up", accept_multiple_files=False,
        )

    # ── Habilidades ───────────────────────────────────────────────────────────
    st.markdown("---")
    st.markdown("#### 🛠️ Habilidades")
    st.caption("Máx. 15 caracteres por habilidade.")
    _tag_list("edit_habilidades", "Habilidade", max_chars=15)

    # ── Links ─────────────────────────────────────────────────────────────────
    st.markdown("---")
    st.markdown("#### 🔗 Links")
    st.caption("Adicione até 6 links (GitHub, LinkedIn, site pessoal, etc.)")
    existing_links = _get("links", [])
    link_rows = []
    for i in range(6):
        lk = existing_links[i] if i < len(existing_links) else {}
        lc1, lc2 = st.columns([1, 3])
        with lc1:
            ln = st.text_input("Nome", value=lk.get("nome",""), max_chars=15,
                               key=f"lnome_{i}", label_visibility="collapsed", placeholder=f"Nome {i+1}")
        with lc2:
            lu = st.text_input("URL", value=lk.get("url",""),
                               key=f"lurl_{i}", label_visibility="collapsed", placeholder="https://...")
        link_rows.append((ln, lu))

    # ── Projetos (carrossel) ──────────────────────────────────────────────────
    st.markdown("---")
    st.markdown("#### 📁 Projetos")

    projetos: list = st.session_state.edit_projetos
    idx: int = st.session_state.edit_proj_idx

    # Botão adicionar projeto
    add_col, _ = st.columns([1, 5])
    with add_col:
        if st.button("＋ Novo projeto", key="proj_add"):
            projetos.append({
                "nome": "", "descricao": "",
                "linkDoProjeto": "", "linkDoRepositorio": "", "linkYoutube": "",
                "tecnologias": [], "imagem": None,
            })
            st.session_state.edit_proj_idx = len(projetos) - 1
            st.rerun()

    if not projetos:
        st.info("Nenhum projeto adicionado. Clique em '＋ Novo projeto' para começar.")
    else:
        # Garante índice válido
        if idx >= len(projetos):
            idx = len(projetos) - 1
            st.session_state.edit_proj_idx = idx

        proj = projetos[idx]

        # Card do projeto
        st.markdown(
            f"<div style='background:#f9fafb;border:1px solid #e5e7eb;border-radius:10px;padding:1.25rem;margin-bottom:0.75rem'>",
            unsafe_allow_html=True,
        )

        # Cabeçalho do card: título + botão fechar
        hdr1, hdr2 = st.columns([10, 1])
        with hdr1:
            st.markdown(
                f"<div style='font-size:0.85rem;color:#6b7280;margin-bottom:0.5rem'>"
                f"Projeto {idx+1} de {len(projetos)}</div>",
                unsafe_allow_html=True,
            )
        with hdr2:
            if st.button("×", key="proj_del", help="Remover este projeto"):
                projetos.pop(idx)
                st.session_state.edit_proj_idx = max(0, idx - 1)
                st.rerun()

        # Campos do projeto
        proj["nome"] = st.text_input(
            "Nome *", value=proj.get("nome",""), max_chars=40, key=f"pnome_{idx}"
        )
        proj["linkDoProjeto"] = st.text_input(
            "Link do Projeto", value=proj.get("linkDoProjeto",""), key=f"plink_{idx}"
        )
        proj["linkDoRepositorio"] = st.text_input(
            "Link do Repositório", value=proj.get("linkDoRepositorio",""), key=f"prepo_{idx}"
        )
        proj["descricao"] = st.text_area(
            "Descrição", value=proj.get("descricao",""), max_chars=400, height=120, key=f"pdesc_{idx}"
        )

        # Tecnologias do projeto (lista dinâmica)
        st.markdown("**Tecnologias**")
        st.caption("Adicione uma tecnologia:")
        techs_key = f"proj_techs_{idx}"
        if techs_key not in st.session_state:
            st.session_state[techs_key] = list(proj.get("tecnologias") or [])
        _tag_list(techs_key, "Tecnologia", max_chars=15)
        proj["tecnologias"] = st.session_state[techs_key]

        st.markdown("</div>", unsafe_allow_html=True)

        # Navegação do carrossel
        nav1, nav2, nav3 = st.columns([1, 6, 1])
        with nav1:
            if st.button("＜", key="proj_prev", disabled=(idx == 0)):
                st.session_state.edit_proj_idx = idx - 1
                st.rerun()
        with nav2:
            dots = "".join(
                f"<span style='display:inline-block;width:8px;height:8px;border-radius:50%;"
                f"background:{'#6366f1' if i==idx else '#d1d5db'};margin:0 3px'></span>"
                for i in range(len(projetos))
            )
            st.markdown(f"<div style='text-align:center;padding-top:0.4rem'>{dots}</div>", unsafe_allow_html=True)
        with nav3:
            if st.button("＞", key="proj_next", disabled=(idx >= len(projetos) - 1)):
                st.session_state.edit_proj_idx = idx + 1
                st.rerun()

    # ── Barra fixa de ações (sempre visível no rodapé) ───────────────────────
    # Espaço para a barra não cobrir conteúdo
    st.markdown("<div style='height:5rem'></div>", unsafe_allow_html=True)

    # Injeta JS que move o container dos botões para posição fixa
    st.markdown("""
    <style>
      /* Fixa o bloco que contém os botões de ação pelo data-key */
      [data-testid="stHorizontalBlock"]:has(button[kind="primary"][data-testid="baseButton-primary"]) {
        position: fixed !important;
        bottom: 0 !important;
        left: 0 !important;
        right: 0 !important;
        z-index: 999 !important;
        background: var(--sticky-bg) !important;
        backdrop-filter: blur(8px) !important;
        border-top: 1px solid var(--border) !important;
        padding: 0.75rem 2rem !important;
        margin: 0 !important;
      }
    </style>
    """, unsafe_allow_html=True)

    bar_c1, bar_c2, bar_c3 = st.columns([6, 1, 1])
    with bar_c2:
        if st.button("Cancelar", use_container_width=True, key="btn_cancel"):
            _reset_state()
            st.session_state.edit_portfolio = False
            username_atual = (st.session_state.get("edit_existing_data") or {}).get("username", "")
            if username_atual:
                st.query_params["username"] = username_atual
            else:
                st.query_params.clear()
            st.rerun()
    with bar_c3:
        if st.button("💾 Salvar", type="primary", use_container_width=True, key="btn_save"):
            _do_save(
                username=st.session_state.get("edit_username", ""),
                nome=st.session_state.get("edit_nome", ""),
                breve=st.session_state.get("edit_breve", ""),
                descricao=st.session_state.get("edit_desc", ""),
                localizacao=st.session_state.get("edit_loc", ""),
                habilidades=st.session_state.edit_habilidades,
                link_rows=link_rows,
                projetos=st.session_state.edit_projetos,
                foto_file=foto_file,
                bg_file=bg_file,
                existing_foto=st.session_state.edit_existing_foto,
                existing_bg=st.session_state.edit_existing_bg,
                token=token,
            )


def _do_save(username, nome, breve, descricao, localizacao,
             habilidades, link_rows, projetos,
             foto_file, bg_file, existing_foto, existing_bg, token):

    errors = []
    if not username.strip():
        errors.append("Username é obrigatório.")
    if not nome.strip():
        errors.append("Nome é obrigatório.")
    for i, proj in enumerate(projetos):
        if not proj.get("nome", "").strip():
            errors.append(f"Projeto {i+1}: nome é obrigatório.")

    if errors:
        for e in errors:
            st.error(e)
        return

    links_list = [
        {"nome": ln.strip(), "url": lu.strip()}
        for ln, lu in link_rows
        if ln.strip() and lu.strip()
    ]

    projetos_list = []
    for i, proj in enumerate(projetos):
        techs = [t.strip() for t in proj.get("tecnologias", []) if t.strip()]
        projetos_list.append({
            "ordem": i + 1,
            "nome": proj["nome"].strip(),
            "descricao": proj.get("descricao", "").strip(),
            "linkDoProjeto":     proj.get("linkDoProjeto", "").strip() or None,
            "linkDoRepositorio": proj.get("linkDoRepositorio", "").strip() or None,
            "linkYoutube":       proj.get("linkYoutube", "").strip() or None,
            "tecnologias": techs,
            "imagem": proj.get("imagem"),
        })

    with st.spinner("Salvando... (pode demorar se houver imagens para processar)"):
        try:
            # Resolve imagens: novo upload tem prioridade;
            # senão baixa a URL existente e reenvia como base64
            foto_req = _file_to_b64(foto_file) if foto_file else _url_to_b64(existing_foto)
            bg_req   = _file_to_b64(bg_file)   if bg_file   else _url_to_b64(existing_bg)

            payload = {
                "username":       username.strip(),
                "nome":           nome.strip(),
                "breveDescricao": breve.strip(),
                "descricao":      descricao.strip(),
                "localizacao":    localizacao.strip(),
                "habilidades":    [h.strip() for h in habilidades if h.strip()],
                "links":          links_list,
                "projetos":       projetos_list,
            }
            if foto_req:
                payload["foto"] = foto_req
            if bg_req:
                payload["background"] = bg_req

            api.save_portfolio(payload, token)
            _reset_state()
            st.session_state.edit_portfolio = False
            st.query_params["username"] = username.strip()
            st.rerun()
        except Exception as e:
            st.error(f"Erro ao salvar: {e}")
