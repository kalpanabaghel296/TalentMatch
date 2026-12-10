import pytest
from app.services.matching_engine import (WEIGHTS, Embedder, experience_score, qualification_score, score_candidates,
                                          skill_score)
from app.services.ranking_service import classify, rank


def test_weights_sum_to_one():
    assert sum(WEIGHTS.values()) == pytest.approx(1.0)


def test_skill_score_exact_partial_missing():
    r = skill_score(["Python", "PyTorch"], ["Python", "TensorFlow", "SQL"], ["AWS"])
    assert r["matched"] == ["Python"]
    assert r["partial"][0]["skill"] == "TensorFlow" and r["partial"][0]["via"] == "PyTorch"
    assert r["missing_required"] == ["SQL"] and r["missing_preferred"] == ["AWS"]
    assert 0 < r["score"] < 100
    assert skill_score(["Python"], ["Python"], [])["score"] == 100


def test_skill_score_no_skills_in_jd_is_neutral_not_zero():
    assert skill_score(["Python"], [], [])["score"] == 50


def test_experience_score_cases():
    assert experience_score(5, True, 3)["score"] == 100
    r = experience_score(1.5, True, 3)
    assert r["score"] == 50 and r["gap_years"] == 1.5
    assert experience_score(0, False, 3)["score"] > 0  # unverifiable != zero
    assert experience_score(0, False, 0)["score"] > 0


def test_qualification_score_cases():
    bach = [{"level": "bachelors", "detail": "B.Tech"}]
    assert qualification_score(bach, "bachelors", [])["score"] == 100
    assert qualification_score(bach, "masters", [])["score"] < 100
    assert qualification_score([], "bachelors", [])["score"] > 0


def test_semantic_similarity_orders_relevant_above_irrelevant():
    jd = "machine learning engineer building neural network models in python for natural language processing"
    docs = ["Trained neural network models for natural language processing in python and machine learning",
            "Pastry chef baking sourdough bread and croissants in a busy bakery"]
    s = Embedder().similarities(jd, docs)
    assert s[0] > s[1] and all(0 <= x <= 100 for x in s)


def _parsed(skills, years, level="bachelors", text="python machine learning"):
    return {"name": "X", "text": text, "skills": skills, "education": [{"level": level, "detail": ""}], "certifications": [],
            "experience": {"years": years, "has_section": True}}


def test_scores_bounded_and_formula_exact():
    res = score_candidates("python machine learning engineer", ["Python", "SQL"], ["AWS"], 3, "bachelors",
                           [_parsed(["Python", "SQL", "AWS"], 10), _parsed([], 0, level="", text="")])
    for r in res:
        assert 0 <= r["matching_score"] <= 100
    b = res[0]["score_breakdown"]
    expected = b["skills"] * .4 + b["semantic"] * .3 + b["experience"] * .2 + b["qualification"] * .1
    assert res[0]["matching_score"] == pytest.approx(expected, abs=0.06)
    assert res[0]["matching_score"] > res[1]["matching_score"]


def test_ranking_order_ties_and_classification():
    class C:
        def __init__(self, n, s): self.name, self.matching_score = n, s
    ranked = rank([C("b", 50), C("a", 50), C("z", 90), C("y", 10)])
    assert [c.name for c in ranked] == ["z", "a", "b", "y"]
    assert classify(80) == "high" and classify(50) == "review" and classify(20) == "low"
