import pytest

from app.services.market import MarketDataError, get_overview, get_quotes_for_profile


@pytest.mark.asyncio
async def test_get_quotes_without_api_key_raises(monkeypatch):
    monkeypatch.delenv("ALPHA_VANTAGE_API_KEY", raising=False)
    with pytest.raises(MarketDataError):
        await get_quotes_for_profile("moderado")


@pytest.mark.asyncio
async def test_get_overview_without_api_key_raises(monkeypatch):
    monkeypatch.delenv("ALPHA_VANTAGE_API_KEY", raising=False)
    with pytest.raises(MarketDataError):
        await get_overview()
