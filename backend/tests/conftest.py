import io
import os
import tempfile

# Must be set before the app is imported: isolated DB + deterministic offline embeddings.
_tmp = tempfile.mkdtemp()
os.environ["DATABASE_URL"] = f"sqlite:///{_tmp}/test.db"
os.environ["USE_FALLBACK_EMBEDDINGS"] = "1"

import pytest  # noqa: E402
from docx import Document  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from reportlab.lib.pagesizes import A4  # noqa: E402
from reportlab.platypus import Paragraph, SimpleDocTemplate  # noqa: E402
from reportlab.lib.styles import getSampleStyleSheet  # noqa: E402

from app.main import app  # noqa: E402

JD = ("We need a Machine Learning Engineer.\nRequirements:\n- 3+ years of experience\n- Bachelor's degree in Computer Science\n"
      "- Python and SQL\n- PyTorch or TensorFlow\n- Docker and REST APIs\nNice to have:\n- AWS\n- FastAPI\n")


def make_pdf(lines):
    buf = io.BytesIO()
    ss = getSampleStyleSheet()
    SimpleDocTemplate(buf, pagesize=A4).build([Paragraph(l, ss["Normal"]) for l in lines])
    return buf.getvalue()


def make_docx(lines):
    d = Document()
    for l in lines:
        d.add_paragraph(l)
    buf = io.BytesIO()
    d.save(buf)
    return buf.getvalue()


def resume_lines(name, skills, exp_line, edu="B.Tech in Computer Science, 2018"):
    return [name, f"{name.lower().replace(' ', '.')}@example.com", "Skills", skills, "Experience", exp_line, "Education", edu]


@pytest.fixture(scope="session")
def client():
    with TestClient(app) as c:
        yield c


@pytest.fixture()
def job(client):
    r = client.post("/api/jobs", json={"title": "ML Engineer", "description": JD})
    assert r.status_code == 201
    yield r.json()
    client.delete(f"/api/jobs/{r.json()['id']}")
