"""
Página de visualização de um portfólio pelo username.
"""

import streamlit as st
import api


def render(username: str):
    # Botão voltar
    if st.button("← Voltar", key="back_view"):
        st.session_state.view_portfolio = None
        st.rerun()

    with st.spinner("Carregando portfólio..."):
        try:
            p = api.get_portfolio_by_username(username)
        except Exception as e:
            st.error(f"Portfólio não encontrado: {e}")
            return

    nome = p.get("nome", username)
    breve = p.get("breveDescricao", "")
    descricao = p.get("descricao", "")
    localizacao = p.get("localizacao", "")
    habilidades = list(p.get("habilidades") or [])
    projetos = p.get("projetos") or []
    links = p.get("links") or []
    foto_url = (p.get("foto") or {}).get("url", "")
    bg_url = (p.get("background") or {}).get("url", "")

    # Background
    if bg_url:
        st.markdown(
            f"<div style='width:100%;height:200px;background:url({bg_url}) center/cover no-repeat;"
            f"border-radius:12px;margin-bottom:1.5rem'></div>",
            unsafe_allow_html=True,
        )

    # Header do perfil
    avatar_html = (
        f"<img src='{foto_url}' style='width:80px;height:80px;border-radius:50%;object-fit:cover;"
        f"border:3px solid white;margin-right:1rem' />"
        if foto_url
        else (
            f"<div style='width:80px;height:80px;border-radius:50%;background:#e0e7ff;"
            f"display:flex;align-items:center;justify-content:center;"
            f"font-size:2rem;font-weight:700;color:#6366f1;margin-right:1rem'>"
            f"{nome[:1].upper()}</div>"
        )
    )

    links_html = ""
    for lk in links:
        lk_nome = lk.get("nome", "Link")
        lk_url = lk.get("url", "#")
        links_html += (
            f"<a href='{lk_url}' target='_blank' "
            f"style='display:inline-block;background:#6366f1;color:white;font-size:0.75rem;"
            f"padding:0.25rem 0.75rem;border-radius:999px;margin-right:0.5rem;"
            f"text-decoration:none;margin-top:0.5rem'>{lk_nome}</a>"
        )

    loc_html = (
        f"<span style='color:#6b7280;font-size:0.85rem'>📍 {localizacao}</span>"
        if localizacao else ""
    )

    st.markdown(f"""
    <div style="display:flex;align-items:flex-start;margin-bottom:1.5rem">
      {avatar_html}
      <div>
        <h1 style="font-size:1.6rem;font-weight:700;color:#1f2937;margin:0">{nome}</h1>
        <div style="color:#6b7280;font-size:0.9rem;margin-bottom:0.25rem">@{username}</div>
        {loc_html}
        <p style="color:#374151;margin-top:0.5rem;font-size:0.95rem">{breve}</p>
        <div>{links_html}</div>
      </div>
    </div>
    """, unsafe_allow_html=True)

    # Sobre
    if descricao:
        st.markdown("---")
        st.markdown("#### Sobre")
        st.markdown(descricao)

    # Habilidades
    if habilidades:
        st.markdown("---")
        st.markdown("#### Habilidades")
        skills_html = "".join(
            f"<span style='background:#e0e7ff;color:#4338ca;font-size:0.85rem;"
            f"padding:0.3rem 0.75rem;border-radius:999px;margin-right:0.5rem;margin-bottom:0.5rem;"
            f"display:inline-block'>{s}</span>"
            for s in habilidades
        )
        st.markdown(f"<div style='display:flex;flex-wrap:wrap'>{skills_html}</div>", unsafe_allow_html=True)

    # Projetos
    if projetos:
        st.markdown("---")
        st.markdown("#### Projetos")
        projetos_sorted = sorted(projetos, key=lambda x: x.get("ordem", 0))
        for proj in projetos_sorted:
            _render_projeto(proj)


def _render_projeto(proj: dict):
    nome = proj.get("nome", "Projeto")
    descricao = proj.get("descricao", "")
    link_proj = proj.get("linkDoProjeto", "")
    link_repo = proj.get("linkDoRepositorio", "")
    link_yt = proj.get("linkYoutube", "")
    tecnologias = list(proj.get("tecnologias") or [])
    img_url = (proj.get("imagem") or {}).get("url", "")

    img_html = (
        f"<img src='{img_url}' style='width:100%;height:160px;object-fit:cover;"
        f"border-radius:8px;margin-bottom:0.75rem' />"
        if img_url else ""
    )

    techs_html = "".join(
        f"<span style='background:#f0fdf4;color:#166534;font-size:0.75rem;"
        f"padding:0.2rem 0.6rem;border-radius:999px;margin-right:0.4rem'>{t}</span>"
        for t in tecnologias
    )

    links_html = ""
    if link_proj:
        links_html += f"<a href='{link_proj}' target='_blank' style='color:#6366f1;font-size:0.85rem;margin-right:1rem'>🔗 Ver projeto</a>"
    if link_repo:
        links_html += f"<a href='{link_repo}' target='_blank' style='color:#6366f1;font-size:0.85rem;margin-right:1rem'>📦 Repositório</a>"
    if link_yt:
        links_html += f"<a href='{link_yt}' target='_blank' style='color:#ef4444;font-size:0.85rem'>▶ YouTube</a>"

    st.markdown(f"""
    <div style="background:white;border:1px solid #e5e7eb;border-radius:10px;
         padding:1rem;margin-bottom:1rem">
      {img_html}
      <h4 style="font-weight:600;color:#1f2937;margin-bottom:0.25rem">{nome}</h4>
      <p style="color:#6b7280;font-size:0.9rem;margin-bottom:0.5rem">{descricao}</p>
      <div style="margin-bottom:0.5rem">{techs_html}</div>
      <div>{links_html}</div>
    </div>
    """, unsafe_allow_html=True)
