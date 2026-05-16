"""
Sistema de tema via CSS custom properties + JS puro.

Fluxo:
1. Python injeta um <style> com variáveis :root e :root.dark
2. Todo HTML customizado usa var(--cor) em inline styles
3. JS muda document.documentElement.classList (dark/light) e salva no localStorage
4. O CSS responde imediatamente — sem Tailwind, sem rerun

Não usamos Tailwind CDN porque ele escaneia o DOM uma vez no load
e não re-escaneia elementos inseridos dinamicamente pelo Streamlit.
"""

import streamlit as st

# ── CSS com variáveis de tema ─────────────────────────────────────────────────
_CSS_VARS = """
<style>
  /* Tema escuro (padrão) */
  :root {
    --bg:         #0f172a;
    --surface:    #1e293b;
    --surface2:   #273548;
    --border:     rgba(255,255,255,0.08);
    --text:       #f1f5f9;
    --text-muted: #94a3b8;
    --text-faint: #64748b;
    --primary:    #818cf8;
    --primary-bg: #312e81;
    --green-bg:   #14532d;
    --green-fg:   #86efac;
    --badge-bg:   #14532d;
    --badge-fg:   #86efac;
    --skill-bg:   #1e1b4b;
    --skill-fg:   #a5b4fc;
    --card-bg:    #1e293b;
    --link-color: #818cf8;
    --red:        #f87171;
  }

  /* Tema claro */
  :root.light {
    --bg:         #f8fafc;
    --surface:    #ffffff;
    --surface2:   #f1f5f9;
    --border:     rgba(0,0,0,0.08);
    --text:       #1e293b;
    --text-muted: #64748b;
    --text-faint: #94a3b8;
    --primary:    #6366f1;
    --primary-bg: #e0e7ff;
    --green-bg:   #dcfce7;
    --green-fg:   #166534;
    --badge-bg:   #dcfce7;
    --badge-fg:   #166534;
    --skill-bg:   #e0e7ff;
    --skill-fg:   #4338ca;
    --card-bg:    #ffffff;
    --link-color: #6366f1;
    --red:        #ef4444;
  }

  /* ── Widgets nativos do Streamlit — respondem ao tema via CSS ── */

  /* Fundo geral do app */
  .stApp, [data-testid="stAppViewContainer"] {
    background-color: var(--bg) !important;
  }
  [data-testid="stMain"], [data-testid="stMainBlockContainer"] {
    background-color: var(--bg) !important;
  }

  /* Texto geral */
  .stApp, .stApp p, .stApp span, .stApp label,
  .stMarkdown, .stMarkdown p {
    color: var(--text) !important;
  }

  /* Inputs de texto */
  [data-testid="stTextInput"] input,
  [data-testid="stTextArea"] textarea,
  [data-testid="stNumberInput"] input {
    background-color: var(--surface) !important;
    color: var(--text) !important;
    border-color: var(--border) !important;
  }

  /* Labels dos inputs */
  [data-testid="stTextInput"] label,
  [data-testid="stTextArea"] label,
  [data-testid="stNumberInput"] label,
  [data-testid="stFileUploader"] label {
    color: var(--text-muted) !important;
  }

  /* Botões secundários (não-primary) */
  [data-testid="stButton"] button[kind="secondary"],
  [data-testid="stButton"] button[kind="tertiary"] {
    background-color: var(--surface2) !important;
    color: var(--text) !important;
    border-color: var(--border) !important;
  }
  [data-testid="stButton"] button[kind="secondary"]:hover,
  [data-testid="stButton"] button[kind="tertiary"]:hover {
    background-color: var(--surface) !important;
    border-color: var(--primary) !important;
  }

  /* Expander */
  [data-testid="stExpander"] {
    background-color: var(--surface) !important;
    border-color: var(--border) !important;
  }
  [data-testid="stExpander"] summary {
    color: var(--text) !important;
  }

  /* File uploader — área e botão Browse files */
  [data-testid="stFileUploader"] {
    background-color: var(--surface) !important;
    border-color: var(--border) !important;
  }
  [data-testid="stFileUploaderDropzone"] {
    background-color: var(--surface2) !important;
    border-color: var(--border) !important;
    color: var(--text-muted) !important;
  }
  /* Botão "Browse files" — todos os seletores possíveis */
  [data-testid="stFileUploaderDropzone"] button,
  [data-testid="stFileUploaderDropzone"] button[kind],
  [data-testid="stFileUploader"] section button,
  [data-testid="stFileUploader"] button[data-testid="baseButton-secondary"],
  [data-testid="stFileUploader"] button[data-testid="baseButton-minimal"] {
    background-color: var(--surface2) !important;
    color: var(--text) !important;
    border: 1px solid var(--border) !important;
  }
  [data-testid="stFileUploaderDropzone"] button:hover,
  [data-testid="stFileUploader"] section button:hover {
    background-color: var(--surface) !important;
    border-color: var(--primary) !important;
  }
  /* Texto dentro do dropzone */
  [data-testid="stFileUploaderDropzone"] span,
  [data-testid="stFileUploaderDropzone"] small,
  [data-testid="stFileUploaderDropzone"] p {
    color: var(--text-muted) !important;
  }

  /* Caption / small text */
  .stCaptionContainer, [data-testid="stCaptionContainer"] {
    color: var(--text-faint) !important;
  }

  /* Divider */
  hr { border-color: var(--border) !important; }

  /* Info / error / warning boxes */
  [data-testid="stNotification"] {
    background-color: var(--surface) !important;
  }

  /* Spinner */
  [data-testid="stSpinner"] { color: var(--text-muted) !important; }

  /* Form */
  [data-testid="stForm"] {
    background-color: var(--surface) !important;
    border-color: var(--border) !important;
  }
  header[data-testid="stHeader"]  { display:none !important; }
  #MainMenu                        { display:none !important; }
  footer                           { display:none !important; }
  [data-testid="stSidebar"]        { display:none !important; }
  ::-webkit-scrollbar { width:5px; }
  ::-webkit-scrollbar-thumb { border-radius:3px; background:var(--border); }

  /* Botão de tema */
  #pm-theme-btn {
    background: var(--surface2);
    border: 1px solid var(--border);
    border-radius: 8px;
    cursor: pointer;
    font-size: 1.1rem;
    padding: 0.3rem 0.6rem;
    line-height: 1;
    transition: opacity 0.15s;
    width: 100%;
    color: var(--text);
  }
  #pm-theme-btn:hover { opacity: 0.8; }
</style>
"""

# ── Script de tema (lê localStorage, aplica classe, define toggle) ────────────
_THEME_SCRIPT = """
<script>
  (function() {
    var saved = localStorage.getItem('pm_theme');
    var dark = saved !== null ? saved === 'dark' : true; // padrão: escuro
    document.documentElement.classList.toggle('light', !dark);
  })();
</script>
"""

_TOGGLE_SCRIPT = """
<button id="pm-theme-btn"></button>
<script>
  (function() {
    var root = document.documentElement;
    var btn  = document.getElementById('pm-theme-btn');

    function isDark() { return !root.classList.contains('light'); }

    function sync() {
      btn.textContent = isDark() ? '☀️' : '🌙';
      btn.title = isDark() ? 'Mudar para claro' : 'Mudar para escuro';
    }

    // Força estilos em botões que resistem ao CSS (ex: Browse files)
    function patchButtons() {
      var surface2 = getComputedStyle(root).getPropertyValue('--surface2').trim();
      var text     = getComputedStyle(root).getPropertyValue('--text').trim();
      var border   = getComputedStyle(root).getPropertyValue('--border').trim();
      document.querySelectorAll(
        '[data-testid="stFileUploaderDropzone"] button, ' +
        '[data-testid="stFileUploader"] section button'
      ).forEach(function(b) {
        b.style.setProperty('background-color', surface2, 'important');
        b.style.setProperty('color', text, 'important');
        b.style.setProperty('border-color', border, 'important');
      });
    }

    sync();

    // Observa mudanças no DOM para aplicar patch em novos botões
    var observer = new MutationObserver(function() { patchButtons(); });
    observer.observe(document.body, { childList: true, subtree: true });
    patchButtons();

    btn.addEventListener('click', function() {
      if (isDark()) {
        root.classList.add('light');
        localStorage.setItem('pm_theme', 'light');
      } else {
        root.classList.remove('light');
        localStorage.setItem('pm_theme', 'dark');
      }
      sync();
      setTimeout(patchButtons, 50);
    });
  })();
</script>
"""


def inject_styles() -> None:
    """Injeta CSS vars + script de tema. Chamar uma vez no topo do app."""
    st.html(_CSS_VARS + _THEME_SCRIPT, unsafe_allow_javascript=True)


def theme_toggle() -> None:
    """Botão de tema — JS puro, sem rerun."""
    st.html(_TOGGLE_SCRIPT, unsafe_allow_javascript=True)


def inject_tailwind() -> None:
    inject_styles()
