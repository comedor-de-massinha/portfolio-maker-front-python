"""
Página de visualização de um portfólio.
Usa st.html para blocos HTML complexos — mais confiável que st.markdown
para HTML com múltiplos elementos e atributos style.
"""

import html as _html
import streamlit as st
import api
import auth


def _e(text) -> str:
    return _html.escape(str(text or ""))


def _safe_url(url) -> str:
    u = str(url or "").strip()
    return u if u.startswith(("http://", "https://")) else ""


def _html_block(content: str) -> None:
    """Renderiza HTML via st.html — não processa markdown, não escapa."""
    st.html(content)


def render(username: str):
    if st.button("← Voltar para listagem", key="back_view"):
        st.query_params.clear()
        st.rerun()

    with st.spinner("Carregando portfólio..."):
        try:
            p = api.get_portfolio_by_username(username)
        except Exception as e:
            st.error(f"Portfólio não encontrado: {e}")
            return

    nome            = p.get("nome", username) or username
    breve           = p.get("breveDescricao", "") or ""
    descricao       = p.get("descricao", "") or ""
    localizacao     = p.get("localizacao", "") or ""
    habilidades     = list(p.get("habilidades") or [])
    projetos        = sorted(p.get("projetos") or [], key=lambda x: x.get("ordem", 0))
    links           = p.get("links") or []
    foto_url        = _safe_url((p.get("foto") or {}).get("url", ""))
    bg_url          = _safe_url((p.get("background") or {}).get("url", ""))
    portfolio_email = p.get("email", "")

    is_owner = auth.is_logged_in() and auth.get_user_email() == portfolio_email

    # ── Background ────────────────────────────────────────────────────────────
    if bg_url:
        _html_block(
            f"<div style='width:100%;height:200px;"
            f"background:url({bg_url}) center/cover no-repeat;"
            f"border-radius:12px;margin-bottom:1rem'></div>"
        )

    # ── Avatar ────────────────────────────────────────────────────────────────
    if foto_url:
        avatar = (
            f"<img src='{foto_url}' style='width:88px;height:88px;border-radius:50%;"
            f"object-fit:cover;border:3px solid var(--border);"
            f"margin-right:1.25rem;flex-shrink:0'/>"
        )
    else:
        avatar = (
            f"<div style='width:88px;height:88px;border-radius:50%;"
            f"background:var(--primary-bg);display:flex;align-items:center;"
            f"justify-content:center;font-size:2.2rem;font-weight:700;"
            f"color:var(--primary);margin-right:1.25rem;flex-shrink:0'>"
            f"{_e(nome[:1].upper())}</div>"
        )

    # ── Links ─────────────────────────────────────────────────────────────────
    links_parts = []
    for lk in links:
        url = _safe_url(lk.get("url", ""))
        if url:
            links_parts.append(
                f"<a href='{url}' target='_blank' rel='noopener' "
                f"style='display:inline-block;background:var(--primary);color:#fff;"
                f"font-size:0.78rem;padding:0.3rem 0.9rem;border-radius:999px;"
                f"margin-right:0.5rem;margin-top:0.4rem;text-decoration:none'>"
                f"{_e(lk.get('nome', 'Link'))}</a>"
            )
    links_html = "".join(links_parts)

    loc_html = (
        f"<div style='font-size:0.85rem;color:var(--text-muted);margin-top:0.2rem'>"
        f"📍 {_e(localizacao)}</div>"
        if localizacao else ""
    )

    # ── Header do perfil ──────────────────────────────────────────────────────
    _html_block(f"""
<div style="display:flex;align-items:flex-start;margin-bottom:1.5rem;
     flex-wrap:wrap;gap:0.5rem">
  {avatar}
  <div style="flex:1;min-width:200px">
    <h1 style="font-size:1.7rem;font-weight:700;color:var(--text);
        margin:0 0 0.1rem 0">{_e(nome)}</h1>
    <div style="font-size:0.9rem;color:var(--text-faint)">@{_e(username)}</div>
    {loc_html}
    <p style="color:var(--text-muted);margin-top:0.5rem;font-size:0.95rem;
        line-height:1.6">{_e(breve)}</p>
    <div style="margin-top:0.25rem">{links_html}</div>
  </div>
</div>
""")

    # ── Botão editar ──────────────────────────────────────────────────────────
    if is_owner:
        if st.button("✏️ Editar meu portfólio", type="primary"):
            st.session_state.edit_portfolio = True
            st.query_params.clear()
            st.rerun()

    # ── Sobre ─────────────────────────────────────────────────────────────────
    if descricao:
        st.divider()
        st.markdown("#### Sobre")
        _html_block(
            f"<p style='color:var(--text-muted);line-height:1.7;"
            f"font-size:0.95rem'>{_e(descricao)}</p>"
        )

    # ── Habilidades ───────────────────────────────────────────────────────────
    if habilidades:
        st.divider()
        st.markdown("#### Habilidades")
        pills = "".join(
            f"<span style='background:var(--skill-bg);color:var(--skill-fg);"
            f"font-size:0.85rem;padding:0.3rem 0.8rem;border-radius:999px;"
            f"margin-right:0.5rem;margin-bottom:0.5rem;display:inline-block'>"
            f"{_e(s)}</span>"
            for s in habilidades
        )
        _html_block(
            f"<div style='display:flex;flex-wrap:wrap;padding:4px 0'>{pills}</div>"
        )

    # ── Projetos ──────────────────────────────────────────────────────────────
    if projetos:
        st.divider()
        st.markdown("#### Projetos")
        n_cols = min(len(projetos), 3)
        proj_cols = st.columns(n_cols, gap="medium")
        for i, proj in enumerate(projetos):
            with proj_cols[i % n_cols]:
                _render_projeto_card(proj)


def _render_projeto_card(proj: dict):
    nome        = proj.get("nome", "Projeto") or "Projeto"
    descricao   = proj.get("descricao", "") or ""
    link_proj   = _safe_url(proj.get("linkDoProjeto", ""))
    link_repo   = _safe_url(proj.get("linkDoRepositorio", ""))
    link_yt     = _safe_url(proj.get("linkYoutube", ""))
    tecnologias = list(proj.get("tecnologias") or [])
    img_url     = _safe_url((proj.get("imagem") or {}).get("url", ""))

    img_html = (
        f"<img src='{img_url}' style='width:100%;height:150px;object-fit:cover;"
        f"border-radius:8px 8px 0 0;display:block'/>"
        if img_url else ""
    )

    techs_parts = [
        f"<span style='background:var(--green-bg);color:var(--green-fg);"
        f"font-size:0.75rem;padding:0.2rem 0.55rem;border-radius:999px;"
        f"margin-right:0.3rem;margin-bottom:0.3rem;display:inline-block'>"
        f"{_e(t)}</span>"
        for t in tecnologias
    ]
    techs_html = "".join(techs_parts)

    action_parts = []
    if link_proj:
        action_parts.append(
            f"<a href='{link_proj}' target='_blank' rel='noopener' "
            f"style='color:var(--link-color);font-size:0.82rem;"
            f"margin-right:0.75rem;text-decoration:none'>🔗 Projeto</a>"
        )
    if link_repo:
        action_parts.append(
            f"<a href='{link_repo}' target='_blank' rel='noopener' "
            f"style='color:var(--link-color);font-size:0.82rem;"
            f"margin-right:0.75rem;text-decoration:none'>📦 Repo</a>"
        )
    if link_yt:
        action_parts.append(
            f"<a href='{link_yt}' target='_blank' rel='noopener' "
            f"style='color:var(--red);font-size:0.82rem;"
            f"text-decoration:none'>▶ YouTube</a>"
        )
    action_html = "".join(action_parts)

    st.html(f"""
<div style="background:var(--card-bg);border:1px solid var(--border);
     border-radius:10px;overflow:hidden;margin-bottom:1rem">
  {img_html}
  <div style="padding:0.9rem">
    <h4 style="font-weight:600;color:var(--text);margin:0 0 0.3rem 0;
        font-size:1rem">{_e(nome)}</h4>
    <p style="color:var(--text-muted);font-size:0.85rem;margin:0 0 0.5rem 0;
        line-height:1.5">{_e(descricao)}</p>
    <div style="display:flex;flex-wrap:wrap;margin-bottom:0.5rem">{techs_html}</div>
    <div style="margin-top:0.5rem">{action_html}</div>
  </div>
</div>
""")
