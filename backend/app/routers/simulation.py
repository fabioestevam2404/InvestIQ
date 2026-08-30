"""InvestIQ — Simulation Router"""

from fastapi import APIRouter, HTTPException

from app.models.schemas import (
    BenchmarkRates,
    ScenariosResponse,
    SimulationRequest,
    SimulationResponse,
)
from app.services.profile_engine import PROFILES
from app.services.simulation import get_benchmark_rates, get_scenarios, run_simulation

router = APIRouter()

VALID_PROFILES = list(PROFILES.keys())


def _check_profile(profile: str):
    if profile not in VALID_PROFILES:
        raise HTTPException(
            status_code=404,
            detail=f"Perfil '{profile}' não encontrado. Opções: {VALID_PROFILES}",
        )


@router.post("/run", response_model=SimulationResponse)
def simulate(body: SimulationRequest):
    """Projeção patrimonial (FV com aportes mensais) vs. benchmarks."""
    _check_profile(body.profile.value)
    return run_simulation(body.profile.value, body.initial_amount, body.monthly_contrib, body.years)


@router.get("/scenarios/{profile}", response_model=ScenariosResponse)
def scenarios(profile: str):
    """Compara 6 cenários de aporte mensal para o mesmo perfil."""
    _check_profile(profile)
    return {"profile": profile, "scenarios": get_scenarios(profile)}


@router.get("/benchmarks", response_model=BenchmarkRates)
def benchmarks():
    """Taxas anuais assumidas para os benchmarks (CDI, Ibovespa, poupança, IPCA)."""
    return get_benchmark_rates()
