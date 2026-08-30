def test_get_portfolio_valid_profile(client):
    response = client.get("/api/portfolio/moderado")
    assert response.status_code == 200
    body = response.json()
    assert body["name"] == "Moderado"
    assert len(body["assets"]) > 0


def test_get_portfolio_invalid_profile_returns_404(client):
    response = client.get("/api/portfolio/inexistente")
    assert response.status_code == 404


def test_allocation_summary_sums_to_100(client):
    response = client.get("/api/portfolio/arrojado/allocation-summary")
    assert response.status_code == 200
    body = response.json()
    total = sum(item["percentage"] for item in body["allocation"])
    assert total == 100


def test_allocation_summary_invalid_profile_returns_404(client):
    response = client.get("/api/portfolio/inexistente/allocation-summary")
    assert response.status_code == 404


def test_risk_metrics_valid_profile(client):
    response = client.get("/api/portfolio/sofisticado/risk-metrics")
    assert response.status_code == 200
    body = response.json()
    assert body["profile"] == "sofisticado"
    assert body["assets_count"] > 0
    assert body["weighted_return"] > 0
