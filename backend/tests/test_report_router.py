import app.routers.report as report_module


def test_insight_without_api_key_returns_400(client, monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    response = client.post(
        "/api/report/insight",
        json={"profile": "moderado", "initial_amount": 100000, "monthly_contrib": 500, "years": 10},
    )
    assert response.status_code == 400


def test_insight_with_api_key_returns_generated_text(client, monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-ant-test-fake-key")
    monkeypatch.setattr(report_module, "generate_insight", lambda **kwargs: "Análise gerada de teste.")

    response = client.post(
        "/api/report/insight",
        json={"profile": "arrojado", "initial_amount": 50000, "monthly_contrib": 1000, "years": 5},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["insight"] == "Análise gerada de teste."
    assert body["profile"] == "arrojado"


def test_insight_invalid_profile_returns_422(client, monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-ant-test-fake-key")
    response = client.post(
        "/api/report/insight",
        json={"profile": "inexistente", "initial_amount": 1000, "years": 5},
    )
    assert response.status_code == 422


def test_summary_valid_profile(client):
    response = client.get("/api/report/summary/conservador")
    assert response.status_code == 200
    body = response.json()
    assert body["profile"]["name"] == "Conservador"
    assert "simulation" in body
    assert body["params"]["initial_amount"] == 100000


def test_summary_invalid_profile_returns_404(client):
    response = client.get("/api/report/summary/inexistente")
    assert response.status_code == 404
