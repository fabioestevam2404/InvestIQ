"""InvestIQ — Pydantic Schemas"""

from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class ProfileType(str, Enum):
    conservador = "conservador"
    moderado    = "moderado"
    arrojado    = "arrojado"
    sofisticado = "sofisticado"


# ── Quiz ─────────────────────────────────────────────────────────────────────

class QuizAnswers(BaseModel):
    answers: dict[int, int]


class ProfileResult(BaseModel):
    profile:     str
    total_score: int
    max_score:   int
    percentage:  float
    risk_label:  str
    description: str


class QuizOption(BaseModel):
    label:  str
    points: int


class QuizQuestion(BaseModel):
    id:          int
    category:    str
    question:    str
    description: str
    options:     list[QuizOption]


class QuizQuestionsResponse(BaseModel):
    questions: list[QuizQuestion]


class ProfileSummary(BaseModel):
    profile:          str
    name:             str
    score_range:      str
    expected_return:  str


class ProfilesListResponse(BaseModel):
    profiles: list[ProfileSummary]


# ── Simulation ────────────────────────────────────────────────────────────────

class SimulationRequest(BaseModel):
    profile:         ProfileType
    initial_amount:  float = Field(..., gt=0, description="Valor inicial em R$")
    monthly_contrib: float = Field(default=0, ge=0, description="Aporte mensal em R$")
    years:           int   = Field(..., ge=1, le=50, description="Horizonte em anos")


class SimulationResponse(BaseModel):
    data:              list[dict[str, Any]]
    weighted_return:   float
    final_carteira:    float
    final_cdi:         float
    final_ibovespa:    float
    gain_vs_cdi:       float
    total_contributed: float
    roi_percentage:    float


class ScenarioResult(BaseModel):
    monthly_contrib:   float
    final_carteira:    float
    total_contributed: float
    roi_percentage:    float


class ScenariosResponse(BaseModel):
    profile:   str
    scenarios: list[ScenarioResult]


class BenchmarkRates(BaseModel):
    cdi:      float = Field(description="Taxa CDI anual assumida (%)")
    ibovespa: float = Field(description="Retorno médio anual assumido do Ibovespa (%)")
    poupanca: float = Field(description="Retorno médio anual assumido da poupança (%)")
    ipca:     float = Field(description="Inflação (IPCA) anual assumida (%)")


# ── Report ────────────────────────────────────────────────────────────────────

class InsightRequest(BaseModel):
    profile:         ProfileType
    initial_amount:  float = Field(default=100000, gt=0)
    monthly_contrib: float = Field(default=0, ge=0)
    years:           int   = Field(default=10, ge=1, le=50)


class InsightResponse(BaseModel):
    insight: str
    profile: str


# ── Market ────────────────────────────────────────────────────────────────────

class MarketQuoteRequest(BaseModel):
    profile: ProfileType


class MarketQuote(BaseModel):
    symbol:         str
    name:           str
    price:          float
    change:         float
    change_percent: float
    volume:         int
    high:           float
    low:            float


class MarketQuotesResponse(BaseModel):
    profile: str
    quotes:  list[MarketQuote]


class MarketOverviewResponse(BaseModel):
    ibovespa: MarketQuote
    sp500_brl: MarketQuote
    ifix:      MarketQuote
