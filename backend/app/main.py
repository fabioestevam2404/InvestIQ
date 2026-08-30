"""InvestIQ — FastAPI application entrypoint."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers import market, portfolio, quiz, report, simulation

app = FastAPI(
    title="InvestIQ API",
    description="Plataforma de recomendação de investimentos com IA — demo educacional.",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    # Demo local: libera geral. Em produção, restrinja a origin ao domínio
    # real do frontend antes de expor publicamente.
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(quiz.router,       prefix="/api/quiz",       tags=["quiz"])
app.include_router(portfolio.router,  prefix="/api/portfolio",  tags=["portfolio"])
app.include_router(simulation.router, prefix="/api/simulation", tags=["simulation"])
app.include_router(market.router,     prefix="/api/market",     tags=["market"])
app.include_router(report.router,     prefix="/api/report",     tags=["report"])


@app.get("/health")
def health():
    return {"status": "ok"}
