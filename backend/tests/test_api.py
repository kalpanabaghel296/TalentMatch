import io
from tests.conftest import make_docx, make_pdf, resume_lines


def _files(items):
    return [("files", (n, io.BytesIO(d), "application/octet-stream")) for n, d in items]


def test_health(client):
    r = client.get("/api/health")
    assert r.status_code == 200 and r.json()["status"] == "ok"


def test_job_validation_and_crud(client):
    assert client.post("/api/jobs", json={"title": "x", "description": "too short"}).status_code == 422
    assert client.get("/api/jobs/99999").status_code == 404
    assert client.delete("/api/jobs/99999").status_code == 404


def test_extract_skills_endpoint(client):
    r = client.post("/api/jobs/extract-skills", json={"text": "We need Python and SQL experts with 2+ years of experience building data pipelines for our analytics team daily."})
    assert r.status_code == 200 and "Python" in r.json()["required_skills"]


def test_upload_ten_resumes_rank_and_export(client, job):
    skill_sets = ["Python, SQL, PyTorch, Docker, REST APIs, AWS, FastAPI", "Python, SQL, TensorFlow, Docker", "Python, SQL",
                  "Python", "JavaScript, React", "Java, Spring", "Python, SQL, Docker, REST APIs", "HTML, CSS", "Python, PyTorch, Docker, REST APIs", "Excel"]
    items = []
    for i, sk in enumerate(skill_sets):
        lines = resume_lines(f"Person Number{chr(65 + i)}", sk, f"Engineer - Co{i} (Jan 201{i % 8} - Dec 202{i % 4})")
        items.append((f"r{i}.pdf" if i % 2 else f"r{i}.docx", make_pdf(lines) if i % 2 else make_docx(lines)))
    r = client.post(f"/api/jobs/{job['id']}/analyze", files=_files(items))
    assert r.status_code == 200 and r.json()["processed"] == 10 and r.json()["failed"] == 0

    cands = client.get(f"/api/jobs/{job['id']}/candidates").json()
    assert len(cands) == 10
    scores = [c["matching_score"] for c in cands]
    assert scores == sorted(scores, reverse=True) and all(0 <= s <= 100 for s in scores)
    assert [c["rank"] for c in cands] == list(range(1, 11))
    assert cands[0]["name"] == "Person NumberA"  # has every required + preferred skill

    # filters keep the global rank
    f = client.get(f"/api/jobs/{job['id']}/candidates", params={"q": "numberc"}).json()
    assert len(f) == 1 and f[0]["rank"] == cands.index(next(c for c in cands if c["name"] == "Person NumberC")) + 1
    assert all(c["matching_score"] >= 50 for c in client.get(f"/api/jobs/{job['id']}/candidates", params={"min_score": 50}).json())

    stats = client.get(f"/api/jobs/{job['id']}/stats").json()
    assert stats["total_candidates"] == 10 and stats["top_candidate"]["id"] == cands[0]["id"]

    d = client.get(f"/api/candidates/{cands[0]['id']}").json()
    assert d["rank"] == 1 and d["explanation"] and "details" in d["score_breakdown"]
    assert client.get("/api/candidates/999999").status_code == 404

    csv_r = client.get(f"/api/jobs/{job['id']}/export")
    assert csv_r.status_code == 200 and csv_r.headers["content-type"].startswith("text/csv")
    assert len(csv_r.text.strip().splitlines()) == 11


def test_invalid_malformed_and_duplicate_files(client, job):
    good = make_pdf(resume_lines("Good Person", "Python, SQL", "Dev - Co (Jan 2020 - Dec 2022)"))
    items = [("good.pdf", good), ("good_copy.pdf", good), ("notes.txt", b"plain text"), ("broken.pdf", b"%PDF-1.4 garbage"),
             ("broken.docx", b"PK\x03\x04garbage"), ("empty.pdf", b"")]
    r = client.post(f"/api/jobs/{job['id']}/analyze", files=_files(items))
    assert r.status_code == 200
    body = r.json()
    status = {x["filename"]: x["status"] for x in body["results"]}
    assert status["good.pdf"] == "processed" and status["good_copy.pdf"] == "duplicate"
    assert all(status[n] == "error" for n in ("notes.txt", "broken.pdf", "broken.docx", "empty.pdf"))
    assert body["processed"] == 1 and body["failed"] == 4 and body["duplicates"] == 1
    # re-uploading the same file in a later request is also flagged
    r2 = client.post(f"/api/jobs/{job['id']}/analyze", files=_files([("again.pdf", good)])).json()
    assert r2["duplicates"] == 1


def test_resume_with_missing_info_is_scored_not_rejected(client, job):
    sparse = make_docx(["Alex Sparse", "Enthusiastic about technology and eager to learn new things every day."])
    r = client.post(f"/api/jobs/{job['id']}/analyze", files=_files([("sparse.docx", sparse)])).json()
    assert r["processed"] == 1
    c = client.get(f"/api/jobs/{job['id']}/candidates").json()[0]
    assert 0 <= c["matching_score"] <= 100


def test_delete_job_cascades(client):
    j = client.post("/api/jobs", json={"title": "Temp", "description": "Python SQL developer " * 10}).json()
    client.post(f"/api/jobs/{j['id']}/analyze", files=_files([("a.pdf", make_pdf(resume_lines("Del Me", "Python", "Dev - X (Jan 2020 - Dec 2021)")))]))
    cid = client.get(f"/api/jobs/{j['id']}/candidates").json()[0]["id"]
    assert client.delete(f"/api/jobs/{j['id']}").status_code == 204
    assert client.get(f"/api/candidates/{cid}").status_code == 404


def test_demo_loader_processes_all_sample_resumes(client):
    r = client.post("/api/demo/load", params={"jd": "ai_ml_engineer"})
    assert r.status_code == 200
    body = r.json()
    assert body["processed"] >= 10 and body["failed"] == 0
    cands = client.get(f"/api/jobs/{body['job_id']}/candidates").json()
    assert cands[0]["matching_score"] >= cands[-1]["matching_score"]
    assert client.post("/api/demo/load", params={"jd": "nope"}).status_code == 400
    client.delete(f"/api/jobs/{body['job_id']}")
