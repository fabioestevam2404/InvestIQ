"""InvestIQ — Quiz (Suitability) Router"""

from fastapi import APIRouter

from app.models.schemas import (
    ProfileResult,
    ProfilesListResponse,
    QuizAnswers,
    QuizQuestionsResponse,
)
from app.services.profile_engine import (
    evaluate_quiz,
    get_quiz_questions,
    list_profiles_summary,
)

router = APIRouter()


@router.get("/questions", response_model=QuizQuestionsResponse)
def get_questions():
    """Retorna as 8 perguntas do quiz de suitability."""
    return {"questions": get_quiz_questions()}


@router.post("/evaluate", response_model=ProfileResult)
def evaluate(body: QuizAnswers):
    """Calcula o perfil de investidor a partir das respostas do quiz."""
    return evaluate_quiz(body.answers)


@router.get("/profiles", response_model=ProfilesListResponse)
def get_profiles():
    """Lista os 4 perfis disponíveis e seus retornos esperados."""
    return {"profiles": list_profiles_summary()}
