import csv
import io
from pathlib import Path
from typing import List, Optional

from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile
from fastapi.responses import StreamingResponse
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.entities import Candidate, Job
from app.schemas.api import (AnalyzeOut, CandidateDetail, CandidateSummary, DashboardStats, FileResult,
                             JobCreate, JobOut, SkillExtractOut, SkillExtractRequest)
from app.services import resume_parser, skill_extractor
from app.services.matching_engine import get_embedder, score_candidates
from app.services.ranking_service import classify, rank
from app.utils.files import MAX_FILES, sha256, validate_upload

router = APIRouter(prefix="/api")


def _job_or_404(db: Session, job_id: int) -> Job:
    job = db.get(Job, job_id)
    if not job:
        raise HTTPException(404, "Job not found")
    return job


def _summary(c: Candidate, rank_no: int) -> CandidateSummary:
    bd = c.score_breakdown or {}
    return CandidateSummary(
        id=c.id, rank=rank_no, name=c.name or "Unknown", email=c.email or "", resume_filename=c.resume_filename,
        experience_years=(c.experience or {}).get("years", 0.0), matching_score=c.matching_score,
        category=classify(c.matching_score), matched_skills=c.matched_skills or [],
        missing_skills=c.missing_skills or {"required": [], "preferred": []},
        score_breakdown={k: bd.get(k, 0.0) for k in ("skills", "semantic", "experience", "qualification")},
    )


def _ranked(db: Session, job_id: int) -> List[Candidate]:
    return rank(db.query(Candidate).filter(Candidate.job_id == job_id, Candidate.status == "processed").all())


@router.get("/health")
def health():
    return {"status": "ok", "embedding_backend": get_embedder().backend}


@router.post("/jobs/extract-skills", response_model=SkillExtractOut)
def extract_skills_from_text(body: SkillExtractRequest):
    if len(body.text.split()) < 15:
        raise HTTPException(422, "Job description is too short (minimum 15 words).")
    s = skill_extractor.split_required_preferred(body.text)
    return SkillExtractOut(required_skills=s["required"], preferred_skills=s["preferred"],
                           required_experience=skill_extractor.extract_required_experience(body.text),
                           required_education=skill_extractor.extract_required_education(body.text))


@router.post("/jobs/parse-file")
async def parse_jd_file(file: UploadFile = File(...)):
    data = await file.read()
    err = validate_upload(file.filename or "", data)
    if err:
        raise HTTPException(400, err)
    try:
        text = resume_parser.extract_text(file.filename, data)
    except resume_parser.ResumeParseError as e:
        raise HTTPException(422, str(e))
    return {"text": text}


@router.post("/jobs", response_model=JobOut, status_code=201)
def create_job(body: JobCreate, db: Session = Depends(get_db)):
    auto = skill_extractor.split_required_preferred(body.description)
    req = [skill_extractor.normalize_skill(s) for s in (body.required_skills if body.required_skills is not None else auto["required"])]
    pref = [skill_extractor.normalize_skill(s) for s in (body.preferred_skills if body.preferred_skills is not None else auto["preferred"])]
    pref = [s for s in dict.fromkeys(pref) if s not in req]
    job = Job(
        title=body.title.strip(), description=body.description, required_skills=list(dict.fromkeys(req)), preferred_skills=pref,
        required_experience=body.required_experience if body.required_experience is not None
        else skill_extractor.extract_required_experience(body.description),
        required_education=body.required_education if body.required_education is not None
        else skill_extractor.extract_required_education(body.description),
    )
    db.add(job)
    db.commit()
    db.refresh(job)
    out = JobOut.model_validate(job)
    return out


@router.get("/jobs", response_model=List[JobOut])
def list_jobs(db: Session = Depends(get_db)):
    jobs = db.query(Job).order_by(Job.created_at.desc(), Job.id.desc()).all()
    counts = dict(db.query(Candidate.job_id, func.count(Candidate.id)).filter(Candidate.status == "processed").group_by(Candidate.job_id).all())
    out = []
    for j in jobs:
        o = JobOut.model_validate(j)
        o.candidate_count = counts.get(j.id, 0)
        out.append(o)
    return out


@router.get("/jobs/{job_id}", response_model=JobOut)
def get_job(job_id: int, db: Session = Depends(get_db)):
    j = _job_or_404(db, job_id)
    o = JobOut.model_validate(j)
    o.candidate_count = db.query(Candidate).filter(Candidate.job_id == job_id, Candidate.status == "processed").count()
    return o


@router.delete("/jobs/{job_id}", status_code=204)
def delete_job(job_id: int, db: Session = Depends(get_db)):
    db.delete(_job_or_404(db, job_id))
    db.commit()


def _process_files(db: Session, job: Job, named: List[tuple]) -> AnalyzeOut:
    """Validate, parse, score and store a batch of (filename, bytes). One bad file never fails the batch."""
    job_id = job.id
    existing_hashes = {h for (h,) in db.query(Candidate.file_hash).filter(Candidate.job_id == job_id).all()}
    results: List[FileResult] = []
    parsed, meta = [], []
    for name, data in named:
        err = validate_upload(name, data)
        if err:
            results.append(FileResult(filename=name, status="error", detail=err))
            continue
        h = sha256(data)
        if h in existing_hashes:
            results.append(FileResult(filename=name, status="duplicate", detail="Identical file already uploaded for this job."))
            continue
        try:
            p = resume_parser.parse_resume(name, data)
        except resume_parser.ResumeParseError as e:
            results.append(FileResult(filename=name, status="error", detail=str(e)))
            continue
        except Exception as e:  # never crash the batch on a malformed file
            results.append(FileResult(filename=name, status="error", detail=f"Unexpected parsing error: {type(e).__name__}"))
            continue
        existing_hashes.add(h)
        parsed.append(p)
        meta.append((name, h))

    if parsed:
        scored = score_candidates(job.description, job.required_skills or [], job.preferred_skills or [],
                                  job.required_experience or 0.0, job.required_education or "", parsed)
        for p, s, (name, h) in zip(parsed, scored, meta):
            c = Candidate(
                job_id=job_id, name=p["name"], email=p["email"], phone=p["phone"], resume_filename=name, file_hash=h,
                extracted_text=p["text"], skills=p["skills"], education=p["education"], experience=p["experience"],
                certifications=p["certifications"], projects=p["projects"], **s,
            )
            db.add(c)
            db.flush()
            results.append(FileResult(filename=name, status="processed", candidate_id=c.id))
        db.commit()

    return AnalyzeOut(
        job_id=job_id, processed=sum(r.status == "processed" for r in results), failed=sum(r.status == "error" for r in results),
        duplicates=sum(r.status == "duplicate" for r in results), embedding_backend=get_embedder().backend, results=results,
    )


@router.post("/jobs/{job_id}/analyze", response_model=AnalyzeOut)
async def analyze(job_id: int, files: List[UploadFile] = File(...), db: Session = Depends(get_db)):
    job = _job_or_404(db, job_id)
    if not files:
        raise HTTPException(400, "No files uploaded")
    if len(files) > MAX_FILES:
        raise HTTPException(400, f"Too many files (max {MAX_FILES} per batch)")
    named = [(f.filename or "unnamed", await f.read()) for f in files]
    return _process_files(db, job, named)


SAMPLE_DIR = Path(__file__).resolve().parents[3] / "sample_data"
DEMO_JDS = {"ai_ml_engineer": "AI / Machine Learning Engineer", "fullstack_developer": "Full-Stack Developer", "data_analyst": "Data Analyst"}


@router.post("/demo/load", response_model=AnalyzeOut)
def load_demo(jd: str = Query("ai_ml_engineer"), db: Session = Depends(get_db)):
    """Create a job from a bundled sample JD and analyze all bundled synthetic resumes."""
    if jd not in DEMO_JDS:
        raise HTTPException(400, f"Unknown sample JD. Choose one of: {', '.join(DEMO_JDS)}")
    jd_file, resume_dir = SAMPLE_DIR / "job_descriptions" / f"{jd}.txt", SAMPLE_DIR / "resumes"
    if not jd_file.exists() or not resume_dir.exists():
        raise HTTPException(404, "Sample data not found. Run: python sample_data/generate_samples.py")
    text = jd_file.read_text()
    auto = skill_extractor.split_required_preferred(text)
    job = Job(title=DEMO_JDS[jd], description=text, required_skills=auto["required"], preferred_skills=auto["preferred"],
              required_experience=skill_extractor.extract_required_experience(text),
              required_education=skill_extractor.extract_required_education(text))
    db.add(job)
    db.commit()
    db.refresh(job)
    named = [(p.name, p.read_bytes()) for p in sorted(resume_dir.iterdir()) if p.suffix.lower() in (".pdf", ".docx")]
    return _process_files(db, job, named)


@router.get("/jobs/{job_id}/candidates", response_model=List[CandidateSummary])
def list_candidates(job_id: int, q: Optional[str] = None, min_score: float = Query(0, ge=0, le=100),
                    max_score: float = Query(100, ge=0, le=100), skill: Optional[str] = None, db: Session = Depends(get_db)):
    _job_or_404(db, job_id)
    out = []
    for i, c in enumerate(_ranked(db, job_id), start=1):  # rank is global, filters don't change it
        if q and q.lower() not in (c.name or "").lower():
            continue
        if not (min_score <= c.matching_score <= max_score):
            continue
        if skill and skill.lower() not in [s.lower() for s in (c.matched_skills or [])]:
            continue
        out.append(_summary(c, i))
    return out


@router.get("/jobs/{job_id}/stats", response_model=DashboardStats)
def job_stats(job_id: int, db: Session = Depends(get_db)):
    _job_or_404(db, job_id)
    ranked = _ranked(db, job_id)
    if not ranked:
        return DashboardStats(total_candidates=0, average_score=0.0, highly_matched=0, needs_review=0)
    scores = [c.matching_score for c in ranked]
    return DashboardStats(
        total_candidates=len(ranked), average_score=round(sum(scores) / len(scores), 1),
        highly_matched=sum(classify(s) == "high" for s in scores), needs_review=sum(classify(s) == "review" for s in scores),
        top_candidate=_summary(ranked[0], 1),
    )


@router.get("/candidates/{candidate_id}", response_model=CandidateDetail)
def candidate_detail(candidate_id: int, db: Session = Depends(get_db)):
    c = db.get(Candidate, candidate_id)
    if not c or c.status != "processed":
        raise HTTPException(404, "Candidate not found")
    ranked = _ranked(db, c.job_id)
    pos = next((i for i, x in enumerate(ranked, 1) if x.id == c.id), len(ranked))
    return CandidateDetail(
        id=c.id, job_id=c.job_id, rank=pos, total_candidates=len(ranked), name=c.name, email=c.email or "", phone=c.phone or "",
        resume_filename=c.resume_filename, skills=c.skills or [], education=c.education or [], experience=c.experience or {},
        certifications=c.certifications or [], projects=c.projects or [], matching_score=c.matching_score,
        category=classify(c.matching_score), score_breakdown=c.score_breakdown or {}, matched_skills=c.matched_skills or [],
        missing_skills=c.missing_skills or {"required": [], "preferred": []}, explanation=c.explanation or "",
        extracted_text=(c.extracted_text or "")[:8000], created_at=c.created_at,
    )


def _csv_safe(v: str) -> str:
    v = str(v or "")
    return "'" + v if v[:1] in ("=", "+", "-", "@") else v  # prevent spreadsheet formula injection


@router.get("/jobs/{job_id}/export")
def export_csv(job_id: int, db: Session = Depends(get_db)):
    job = _job_or_404(db, job_id)
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["Rank", "Name", "Email", "Experience (yrs)", "Match Score", "Skill Score", "Semantic Score", "Experience Score",
                "Qualification Score", "Matched Skills", "Missing Required Skills", "Missing Preferred Skills", "File"])
    for i, c in enumerate(_ranked(db, job_id), 1):
        bd = c.score_breakdown or {}
        ms = c.missing_skills or {}
        w.writerow([i, _csv_safe(c.name), _csv_safe(c.email), (c.experience or {}).get("years", 0), c.matching_score, bd.get("skills"),
                    bd.get("semantic"), bd.get("experience"), bd.get("qualification"), "; ".join(c.matched_skills or []),
                    "; ".join(ms.get("required", [])), "; ".join(ms.get("preferred", [])), _csv_safe(c.resume_filename)])
    buf.seek(0)
    safe = "".join(ch if ch.isalnum() else "_" for ch in job.title)[:40]
    return StreamingResponse(iter([buf.getvalue()]), media_type="text/csv",
                             headers={"Content-Disposition": f'attachment; filename="candidates_{safe}.csv"'})
