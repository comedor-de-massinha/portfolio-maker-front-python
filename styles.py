"""
Injeta o CDN do Tailwind CSS e estilos globais na página.
"""

import streamlit as st

TAILWIND_CDN = """
<script src="https://cdn.tailwindcss.com"></script>
<script>
  tailwind.config = {
    theme: {
      extend: {
        colors: {
          primary: '#6366f1',
          'primary-dark': '#4f46e5',
        }
      }
    }
  }
</script>
"""

GLOBAL_CSS = """
<style>
  /* Remove padding padrão do Streamlit */
  .block-container { padding-top: 1rem !important; }
  header[data-testid="stHeader"] { display: none !important; }
  #MainMenu { display: none !important; }
  footer { display: none !important; }

  /* Modal overlay */
  .pm-modal-overlay {
    position: fixed; inset: 0;
    background: rgba(0,0,0,0.5);
    z-index: 9999;
    display: flex; align-items: center; justify-content: center;
  }
  .pm-modal {
    background: white; border-radius: 12px;
    padding: 2rem; width: 100%; max-width: 420px;
    box-shadow: 0 20px 60px rgba(0,0,0,0.3);
  }

  /* Card de portfólio */
  .pm-card {
    background: white; border-radius: 12px;
    border: 1px solid #e5e7eb;
    padding: 1.25rem;
    transition: box-shadow 0.2s;
    cursor: pointer;
  }
  .pm-card:hover { box-shadow: 0 4px 20px rgba(99,102,241,0.15); }

  /* Scrollbar fina */
  ::-webkit-scrollbar { width: 6px; }
  ::-webkit-scrollbar-track { background: #f1f5f9; }
  ::-webkit-scrollbar-thumb { background: #c7d2fe; border-radius: 3px; }
</style>
"""


def inject_tailwind():
    """Deve ser chamado uma vez no início de cada página."""
    st.markdown(TAILWIND_CDN + GLOBAL_CSS, unsafe_allow_html=True)
