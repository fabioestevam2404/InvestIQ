import app.routers.market as market_module
from app.services.market import MarketDataError

_FAKE_QUOTE = {
    "symbol": "ITUB4.SAO", "name": "Blue Chips", "price": 32.5, "change": 0.5,
    "change_percent": 1.5, "volume": 1000, "high": 33.0, "low": 31.5,
}


async def _fake_quotes(profile_key):
    return [_FAKE_QUOTE]


async def _fake_overview():
    return {"ibovespa": _FAKE_QUOTE, "sp500_brl": _FAKE_QUOTE, "ifix": _FAKE_QUOTE}


async def _raise_market_error(*args, **kwargs):
    raise MarketDataError("ALPHA_VANTAGE_API_KEY não configurada.")


def test_quotes_success(client, monkeypatch):
    monkeypatch.setattr(market_module, "get_quotes_for_profile", _fake_quotes)
    response = client.post("/api/market/quotes", json={"profile": "arrojado"})
    assert response.status_code == 200
    body = response.json()
    assert body["profile"] == "arrojado"
    assert body["quotes"][0]["symbol"] == "ITUB4.SAO"


def test_quotes_market_error_returns_502(client, monkeypatch):
    monkeypatch.setattr(market_module, "get_quotes_for_profile", _raise_market_error)
    response = client.post("/api/market/quotes", json={"profile": "arrojado"})
    assert response.status_code == 502


def test_quotes_invalid_profile_returns_422(client):
    response = client.post("/api/market/quotes", json={"profile": "inexistente"})
    assert response.status_code == 422


def test_overview_success(client, monkeypatch):
    monkeypatch.setattr(market_module, "get_overview", _fake_overview)
    response = client.post("/api/market/overview")
    assert response.status_code == 200
    body = response.json()
    assert body["ibovespa"]["symbol"] == "ITUB4.SAO"


def test_overview_market_error_returns_502(client, monkeypatch):
    monkeypatch.setattr(market_module, "get_overview", _raise_market_error)
    response = client.post("/api/market/overview")
    assert response.status_code == 502
