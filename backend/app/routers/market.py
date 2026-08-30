"""InvestIQ — Market Data Router"""

from fastapi import APIRouter, HTTPException

from app.models.schemas import (
    MarketOverviewResponse,
    MarketQuoteRequest,
    MarketQuotesResponse,
)
from app.services.market import MarketDataError, get_overview, get_quotes_for_profile

router = APIRouter()


@router.post("/quotes", response_model=MarketQuotesResponse)
async def quotes(body: MarketQuoteRequest):
    """Cotações reais (Alpha Vantage) para os ativos negociáveis do perfil."""
    try:
        result = await get_quotes_for_profile(body.profile.value)
    except MarketDataError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    return {"profile": body.profile.value, "quotes": result}


@router.post("/overview", response_model=MarketOverviewResponse)
async def overview():
    """Visão geral: Ibovespa, S&P 500 (BRL) e IFIX, via proxies de ETF."""
    try:
        return await get_overview()
    except MarketDataError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
