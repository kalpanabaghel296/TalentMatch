"""Hybrid, explainable matching engine.

Final = 0.40*Skill + 0.30*Semantic + 0.20*Experience + 0.10*Qualification   (each 0-100)
"""
import logging
import os
from typing import Dict, List, Optional

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

logger = logging.getLogger(__name__)

WEIGHTS = {"skills": 0.40, "semantic": 0.30, "experience": 0.20, "qualification": 0.10}
MODEL_NAME = "all-MiniLM-L6-v2"

# Skills that are close substitutes: partial credit (never full credit) when the exact one is absent.
RELATED = {
    "PyTorch": {"TensorFlow": 0.6, "Deep Learning": 0.4},
    "TensorFlow": {"PyTorch": 0.6, "Deep Learning": 0.4},
    "FastAPI": {"Flask": 0.6, "Django": 0.5, "REST APIs": 0.4},
    "Flask": {"FastAPI": 0.6, "Django": 0.5, "REST APIs": 0.4},
    "Django": {"Flask": 0.5, "FastAPI": 0.5},
    "AWS": {"Azure": 0.5, "GCP": 0.5},
    "Azure": {"AWS": 0.5, "GCP": 0.5},
    "GCP": {"AWS": 0.5, "Azure": 0.5},
    "Machine Learning": {"Deep Learning": 0.5, "Scikit-learn": 0.5},
    "Deep Learning": {"Machine Learning": 0.4},
    "NLP": {"LLMs": 0.6},
    "LLMs": {"NLP": 0.5},
    "Model Deployment": {"Docker": 0.4},
    "JavaScript": {"TypeScript": 0.8},
    "TypeScript": {"JavaScript": 0.7},
    "Kubernetes": {"Docker": 0.4},
    "Data Analysis": {"Pandas": 0.5, "Statistics": 0.4},
}
EDU_RANK = {"": 0, "diploma": 1, "bachelors": 2, "masters": 3, "phd": 4}
EDU_LABEL = {"diploma": "Diploma", "bachelors": "Bachelor's", "masters": "Master's", "phd": "PhD"}


class Embedder:
    """Sentence-Transformers embedder with a TF-IDF fallback (used only if the model cannot be loaded)."""

    def __init__(self):
        self.model = None
        self.backend = "tfidf-fallback"
        if os.getenv("USE_FALLBACK_EMBEDDINGS") != "1":
            try:
                from sentence_transformers import SentenceTransformer

                self.model = SentenceTransformer(MODEL_NAME)
                self.backend = MODEL_NAME
            except Exception as e:  # offline, not installed, etc.
                logger.warning("Could not load %s (%s). Falling back to TF-IDF similarity.", MODEL_NAME, e)

    def similarities(self, jd_text: str, resume_texts: List[str]) -> List[float]:
        """Cosine similarity of each resume to the JD, mapped to 0-100."""
        if not resume_texts:
            return []
        if self.model is not None:
            emb = self.model.encode([jd_text] + resume_texts, normalize_embeddings=True)
            cos = emb[1:] @ emb[0]
            # MiniLM cosine for related JD/resume pairs is typically ~0.15 (unrelated) to ~0.65 (very close)
            return [float(np.clip((c - 0.10) / 0.55, 0, 1) * 100) for c in cos]
        vec = TfidfVectorizer(stop_words="english", sublinear_tf=True, ngram_range=(1, 2), min_df=1)
        mat = vec.fit_transform([jd_text] + resume_texts)
        cos = (mat[1:] @ mat[0].T).toarray().ravel()
        return [float(np.clip(c / 0.45, 0, 1) * 100) for c in cos]


_embedder: Optional[Embedder] = None


def get_embedder() -> Embedder:
    global _embedder
    if _embedder is None:
        _embedder = Embedder()
    return _embedder


def skill_score(cand_skills: List[str], required: List[str], preferred: List[str]) -> Dict:
    have = set(cand_skills)

    def credit(skill: str):
        if skill in have:
            return 1.0, None
        best, via = 0.0, None
        for rel, w in RELATED.get(skill, {}).items():
            if rel in have and w > best:
                best, via = w, rel
        return best, via

    matched, partial, missing_req, missing_pref = [], [], [], []
    req_total = pref_total = 0.0
    for s in required:
        c, via = credit(s)
        req_total += c
        if c == 1.0:
            matched.append(s)
        elif c > 0:
            partial.append({"skill": s, "via": via, "credit": c})
        else:
            missing_req.append(s)
    for s in preferred:
        c, via = credit(s)
        pref_total += c
        if c == 1.0:
            matched.append(s)
        elif c > 0:
            partial.append({"skill": s, "via": via, "credit": c})
        else:
            missing_pref.append(s)

    req_pct = req_total / len(required) * 100 if required else None
    pref_pct = pref_total / len(preferred) * 100 if preferred else None
    if req_pct is not None and pref_pct is not None:
        score = 0.75 * req_pct + 0.25 * pref_pct
    elif req_pct is not None:
        score = req_pct
    elif pref_pct is not None:
        score = pref_pct
    else:
        score = 50.0  # JD listed no recognisable skills: neutral, not zero
    return {
        "score": round(score, 1), "matched": matched, "partial": partial,
        "missing_required": missing_req, "missing_preferred": missing_pref,
        "required_pct": req_pct, "preferred_pct": pref_pct,
    }


def experience_score(cand_years: float, has_section: bool, required_years: float) -> Dict:
    if required_years <= 0:
        score = 100.0 if cand_years > 0 else 60.0  # no requirement stated -> don't penalise heavily
        gap = 0.0
    elif cand_years <= 0 and not has_section:
        score, gap = 35.0, required_years  # could not verify: low but not zero
    else:
        score = min(cand_years / required_years, 1.0) * 100
        gap = max(required_years - cand_years, 0.0)
    return {"score": round(score, 1), "candidate_years": cand_years, "required_years": required_years, "gap_years": round(gap, 1)}


def qualification_score(education: List[Dict], required_level: str, certifications: List[str]) -> Dict:
    best = max((EDU_RANK.get(e["level"], 0) for e in education), default=0)
    req = EDU_RANK.get(required_level, 0)
    if best == 0:
        score = 40.0  # not detected: unverified rather than zero
    elif req == 0:
        score = 85.0 if best >= 2 else 65.0
    elif best >= req:
        score = 100.0
    else:
        score = max(30.0, 100.0 - 35.0 * (req - best))
    if certifications and score < 100:
        score = min(100.0, score + 5)
    level_name = next((k for k, v in EDU_RANK.items() if v == best and k), "")
    return {"score": round(score, 1), "highest_level": level_name, "required_level": required_level, "certifications": len(certifications)}


def build_explanation(name: str, sk: Dict, ex: Dict, qu: Dict, sem: float, final: float) -> str:
    parts = []
    m = sk["matched"]
    if m:
        parts.append(f"Candidate demonstrates alignment with {len(m)} listed skills, including {', '.join(m[:5])}.")
    else:
        parts.append("The resume does not explicitly show any of the listed skills.")
    for p in sk["partial"][:2]:
        parts.append(f"{p['skill']} is not stated, but related experience with {p['via']} earns partial credit.")
    if sk["missing_required"]:
        parts.append(f"Required skills not found in the resume: {', '.join(sk['missing_required'][:6])}.")
    if sk["missing_preferred"]:
        parts.append(f"Preferred skills not found: {', '.join(sk['missing_preferred'][:4])}.")
    if ex["required_years"] > 0:
        if ex["gap_years"] <= 0:
            parts.append(f"Estimated {ex['candidate_years']} years of experience meets the {ex['required_years']:g}-year requirement.")
        elif ex["candidate_years"] > 0:
            parts.append(f"Estimated {ex['candidate_years']} years of experience is {ex['gap_years']} years short of the {ex['required_years']:g} required.")
        else:
            parts.append(f"Work experience duration could not be verified from the resume (required: {ex['required_years']:g} years).")
    if qu["highest_level"]:
        parts.append(f"Highest detected qualification: {EDU_LABEL.get(qu['highest_level'], qu['highest_level'])}.")
    else:
        parts.append("No formal education level was detected in the resume.")
    tier = "strong" if sem >= 65 else "moderate" if sem >= 40 else "limited"
    parts.append(f"Overall text similarity to the job description is {tier} ({sem:.0f}/100).")
    return " ".join(parts)


def score_candidates(jd_text: str, required: List[str], preferred: List[str], required_years: float,
                     required_edu: str, parsed: List[Dict]) -> List[Dict]:
    sems = get_embedder().similarities(jd_text, [p["text"] for p in parsed])
    results = []
    for p, sem in zip(parsed, sems):
        sk = skill_score(p["skills"], required, preferred)
        ex = experience_score(p["experience"]["years"], p["experience"]["has_section"], required_years)
        qu = qualification_score(p["education"], required_edu, p["certifications"])
        final = (sk["score"] * WEIGHTS["skills"] + sem * WEIGHTS["semantic"]
                 + ex["score"] * WEIGHTS["experience"] + qu["score"] * WEIGHTS["qualification"])
        final = float(np.clip(final, 0, 100))
        results.append({
            "matching_score": round(final, 1),
            "score_breakdown": {
                "skills": sk["score"], "semantic": round(sem, 1),
                "experience": ex["score"], "qualification": qu["score"],
                "weights": WEIGHTS, "embedding_backend": get_embedder().backend,
                "details": {"skills": sk, "experience": ex, "qualification": qu},
            },
            "matched_skills": sk["matched"],
            "missing_skills": {"required": sk["missing_required"], "preferred": sk["missing_preferred"]},
            "explanation": build_explanation(p["name"], sk, ex, qu, sem, final),
        })
    return results
