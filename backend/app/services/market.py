"""
InvestIQ — Market Data Service
Cliente para a API Alpha Vantage (cotações reais). Só ativos com `ticker`
definido em profile_engine (Ações/BDR/FII/ETF) são cotados — Renda Fixa e
Fundos não têm cotação de mercado no mesmo sentido, e Cripto exigiria um
endpoint diferente da Alpha Vantage (fora de escopo por ora).
"""
import os
from typing import Any

import httpx

from app.services.profile_engine import PROFILES

_BASE_URL = "https://www.alphavantage.co/query"

# Tickers de referência para os índices/benchmarks do overview — proxies
# via ETF, já que a Alpha Vantage não expõe os índices brasileiros
# diretamente no plano gratuito.
_OVERVIEW_TICKERS = {
    "ibovespa":  ("BOVA11.SAO", "Ibovespa (via BOVA11)"),
    "sp500_brl": ("IVVB11.SAO", "S&P 500 em BRL (via IVVB11)"),
    "ifix":      ("XFIX11.SAO", "IFIX (via XFIX11)"),
}


class MarketDataError(Exception):
    """Erro ao consultar a Alpha Vantage — rate limit, símbolo inválido, etc."""


def _get_api_key() -> str:
    api_key = os.getenv("ALPHA_VANTAGE_API_KEY")
    if not api_key:
        raise MarketDataError("ALPHA_VANTAGE_API_KEY não configurada.")
    return api_key


async def _fetch_quote(client: httpx.AsyncClient, symbol: str, name: str, api_key: str) -> dict[str, Any]:
    response = await client.get(
        _BASE_URL,
        params={"function": "GLOBAL_QUOTE", "symbol": symbol, "apikey": api_key},
        timeout=10.0,
    )
    response.raise_for_status()
    payload = response.json()

    # A Alpha Vantage responde 200 mesmo em erro — sinaliza via essas chaves.
    if "Note" in payload:
        raise MarketDataError(f"Rate limit da Alpha Vantage atingido: {payload['Note']}")
    if "Information" in payload:
        raise MarketDataError(f"Alpha Vantage: {payload['Information']}")

    quote = payload.get("Global Quote") or {}
    if not quote:
        raise MarketDataError(f"Símbolo '{symbol}' não retornou cotação.")

    change_percent = quote.get("10. change percent", "0%").rstrip("%")
    return {
        "symbol":         symbol,
        "name":           name,
        "price":          float(quote.get("05. price", 0)),
        "change":         float(quote.get("09. change", 0)),
        "change_percent": float(change_percent) if change_percent else 0.0,
        "volume":         int(float(quote.get("06. volume", 0))),
        "high":           float(quote.get("03. high", 0)),
        "low":            float(quote.get("04. low", 0)),
    }


async def get_quotes_for_profile(profile_key: str) -> list[dict[str, Any]]:
    api_key = _get_api_key()
    portfolio = PROFILES[profile_key]
    quotable = [a for a in portfolio["assets"] if a.get("ticker")]

    async with httpx.AsyncClient() as client:
        return [
            await _fetch_quote(client, asset["ticker"], asset["name"], api_key)
            for asset in quotable
        ]


async def get_overview() -> dict[str, dict[str, Any]]:
    api_key = _get_api_key()
    async with httpx.AsyncClient() as client:
        return {
            key: await _fetch_quote(client, symbol, name, api_key)
            for key, (symbol, name) in _OVERVIEW_TICKERS.items()
        }
