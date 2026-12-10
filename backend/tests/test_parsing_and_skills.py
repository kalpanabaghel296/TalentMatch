import pytest
from app.services import resume_parser as rp
from app.services.skill_extractor import (extract_required_experience, extract_skills, normalize_skill,
                                          split_required_preferred)
from tests.conftest import JD, make_docx, make_pdf, resume_lines

LINES = resume_lines("Jane Doe", "Python, SQL, PyTorch, Docker", "ML Engineer - Acme (Jan 2019 - Dec 2022)")


def test_pdf_parsing():
    p = rp.parse_resume("jane.pdf", make_pdf(LINES))
    assert p["name"] == "Jane Doe" and p["email"] == "jane.doe@example.com"
    assert {"Python", "SQL", "PyTorch", "Docker"} <= set(p["skills"])
    assert p["experience"]["years"] == pytest.approx(4.0, abs=0.1)


def test_docx_parsing():
    p = rp.parse_resume("jane.docx", make_docx(LINES))
    assert p["name"] == "Jane Doe"
    assert p["education"][0]["level"] == "bachelors"


def test_corrupt_and_unsupported_files_raise_cleanly():
    with pytest.raises(rp.ResumeParseError):
        rp.parse_resume("bad.pdf", b"%PDF-1.4 not really a pdf")
    with pytest.raises(rp.ResumeParseError):
        rp.parse_resume("bad.docx", b"PK garbage")
    with pytest.raises(rp.ResumeParseError):
        rp.parse_resume("notes.txt", b"hello world " * 10)


def test_missing_information_does_not_crash():
    p = rp.parse_resume("sparse.docx", make_docx(["Alex", "I enjoy learning new technologies and working with teams."]))
    assert p["email"] == "" and p["skills"] == [] and p["experience"]["years"] == 0


def test_skill_extraction_synonyms_and_boundaries():
    s = extract_skills("Built sklearn models, used k8s, Postgres, and JavaScript. Also Javascript-heavy; no javascripting.")
    assert {"Scikit-learn", "Kubernetes", "SQL", "JavaScript"} <= set(s)
    assert "Java" not in extract_skills("I know JavaScript only")  # word boundary: java != javascript
    assert normalize_skill("pytorch") == "PyTorch"


def test_required_vs_preferred_split_and_experience():
    s = split_required_preferred(JD)
    assert {"Python", "SQL", "Docker"} <= set(s["required"])
    assert {"AWS", "FastAPI"} <= set(s["preferred"]) and not set(s["required"]) & set(s["preferred"])
    assert extract_required_experience(JD) == 3.0
