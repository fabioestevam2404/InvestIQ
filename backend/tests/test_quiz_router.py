def test_get_questions(client):
    response = client.get("/api/quiz/questions")
    assert response.status_code == 200
    body = response.json()
    assert len(body["questions"]) == 8


def test_evaluate_returns_profile(client):
    response = client.post("/api/quiz/evaluate", json={"answers": {str(i): 10 for i in range(1, 9)}})
    assert response.status_code == 200
    body = response.json()
    assert body["profile"] == "sofisticado"
    assert body["total_score"] == 80


def test_evaluate_matches_readme_curl_example(client):
    # Mesmo exemplo documentado no README: soma 50 -> faixa "moderado" (31-55)
    answers = {"1": 6, "2": 7, "3": 7, "4": 7, "5": 4, "6": 5, "7": 7, "8": 7}
    response = client.post("/api/quiz/evaluate", json={"answers": answers})
    assert response.status_code == 200
    body = response.json()
    assert body["total_score"] == sum(answers.values())


def test_get_profiles_lists_all_four(client):
    response = client.get("/api/quiz/profiles")
    assert response.status_code == 200
    body = response.json()
    assert {p["profile"] for p in body["profiles"]} == {
        "conservador", "moderado", "arrojado", "sofisticado",
    }
