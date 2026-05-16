"""
Cliente HTTP para o backend PortfolioMaker.
Base URL: https://portfoliomakerback.onrender.com
"""

import requests

BASE_URL = "https://portfoliomakerback.onrender.com"


def _headers(token: str | None = None) -> dict:
    h = {"Content-Type": "application/json"}
    if token:
        h["Authorization"] = f"Bearer {token}"
    return h


# ── Auth ──────────────────────────────────────────────────────────────────────

def login(email: str, senha: str) -> dict:
    """Retorna {'token': str} ou lança exceção."""
    resp = requests.post(
        f"{BASE_URL}/login",
        json={"email": email, "senha": senha},
        timeout=15,
    )
    resp.raise_for_status()
    return resp.json()


def cadastro(email: str, senha: str) -> dict:
    """Retorna {'token': str} ou lança exceção."""
    resp = requests.post(
        f"{BASE_URL}/cadastro",
        json={"email": email, "senha": senha},
        timeout=15,
    )
    resp.raise_for_status()
    return resp.json()


# ── Portfolios ────────────────────────────────────────────────────────────────

def get_portfolios() -> list:
    """Lista todos os portfólios."""
    resp = requests.get(f"{BASE_URL}/portfolios", timeout=15)
    resp.raise_for_status()
    return resp.json()


def get_portfolio_by_username(username: str) -> dict:
    resp = requests.get(
        f"{BASE_URL}/portfolios/username/{username}", timeout=15
    )
    resp.raise_for_status()
    return resp.json()


def get_portfolio_by_email(email: str) -> dict:
    resp = requests.get(
        f"{BASE_URL}/portfolios/email/{email}", timeout=15
    )
    resp.raise_for_status()
    return resp.json()


def save_portfolio(payload: dict, token: str) -> dict:
    """Cria ou atualiza o portfólio do usuário autenticado."""
    resp = requests.post(
        f"{BASE_URL}/portfolios/save",
        json=payload,
        headers=_headers(token),
        timeout=20,
    )
    resp.raise_for_status()
    return resp.json()
