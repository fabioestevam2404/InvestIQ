import pytest

from app.services.profile_engine import (
    _MAX_SCORE,
    PROFILES,
    evaluate_quiz,
    get_portfolio,
    get_quiz_questions,
    list_profiles_summary,
)


@pytest.mark.parametrize("profile_key", list(PROFILES.keys()))
def test_each_profile_allocations_sum_to_100(profile_key):
    portfolio = get_portfolio(profile_key)
    total_allocation = sum(a["allocation"] for a in portfolio["assets"])
    assert total_allocation == pytest.approx(100)


@pytest.mark.parametrize("profile_key", list(PROFILES.keys()))
def test_each_profile_has_required_fields(profile_key):
    portfolio = get_portfolio(profile_key)
    for field in ("name", "subtitle", "description", "color", "weighted_return", "risk_score", "characteristics", "assets"):
        assert field in portfolio
    assert len(portfolio["assets"]) > 0
    for asset in portfolio["assets"]:
        for field in ("name", "type", "description", "allocation", "annual_return", "risk", "risk_color", "liquidity"):
            assert field in asset


def test_risk_score_increases_with_profile_aggressiveness():
    order = ["conservador", "moderado", "arrojado", "sofisticado"]
    scores = [PROFILES[key]["risk_score"] for key in order]
    assert scores == sorted(scores)


def test_weighted_return_increases_with_profile_aggressiveness():
    order = ["conservador", "moderado", "arrojado", "sofisticado"]
    returns = [PROFILES[key]["weighted_return"] for key in order]
    assert returns == sorted(returns)


def test_list_profiles_summary_returns_all_four():
    summary = list_profiles_summary()
    assert {p["profile"] for p in summary} == set(PROFILES.keys())


def test_quiz_has_eight_questions():
    questions = get_quiz_questions()
    assert len(questions) == 8
    for q in questions:
        assert len(q["options"]) > 0


def test_max_score_is_eighty():
    assert _MAX_SCORE == 80


def test_evaluate_quiz_all_zero_is_conservador():
    result = evaluate_quiz({i: 0 for i in range(1, 9)})
    assert result.profile == "conservador"
    assert result.total_score == 0


def test_evaluate_quiz_all_max_is_sofisticado():
    result = evaluate_quiz({i: 10 for i in range(1, 9)})
    assert result.profile == "sofisticado"
    assert result.total_score == _MAX_SCORE
    assert result.percentage == 100.0


def test_evaluate_quiz_boundary_moderado():
    # 31 pontos deve cair em "moderado" (faixa 31-55), não "conservador" (0-30)
    answers = {1: 6, 2: 6, 3: 6, 4: 6, 5: 3, 6: 0, 7: 0, 8: 4}
    result = evaluate_quiz(answers)
    assert result.total_score == 31
    assert result.profile == "moderado"


def test_evaluate_quiz_response_matches_portfolio_description():
    result = evaluate_quiz({i: 0 for i in range(1, 9)})
    assert result.description == get_portfolio("conservador")["description"]
