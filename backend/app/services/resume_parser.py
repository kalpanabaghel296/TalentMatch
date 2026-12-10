"""Resume parsing: PDF (PyMuPDF), DOCX (python-docx), then rule-based field extraction."""
import io
import re
from datetime import date
from typing import Dict, List, Optional

import pymupdf  # PyMuPDF
from docx import Document

from app.services.skill_extractor import extract_skills

MAX_TEXT_CHARS = 200_000
SECTION_NAMES = {
    "education": ["education", "academic background", "academics", "qualifications"],
    "experience": ["experience", "work experience", "professional experience", "employment", "work history", "internships"],
    "projects": ["projects", "personal projects", "academic projects"],
    "skills": ["skills", "technical skills", "core competencies", "key skills"],
    "certifications": ["certifications", "certificates", "licenses", "courses"],
    "summary": ["summary", "profile", "objective", "about"],
}


class ResumeParseError(Exception):
    pass


def extract_text_from_pdf(data: bytes) -> str:
    try:
        with pymupdf.open(stream=data, filetype="pdf") as doc:
            if doc.is_encrypted:
                raise ResumeParseError("PDF is password protected")
            text = "\n".join(page.get_text() for page in doc)
    except ResumeParseError:
        raise
    except Exception as e:
        raise ResumeParseError(f"Could not read PDF: {e}") from e
    return text


def extract_text_from_docx(data: bytes) -> str:
    try:
        doc = Document(io.BytesIO(data))
        parts = [p.text for p in doc.paragraphs]
        for table in doc.tables:
            for row in table.rows:
                parts.append(" | ".join(c.text for c in row.cells))
        return "\n".join(parts)
    except Exception as e:
        raise ResumeParseError(f"Could not read DOCX: {e}") from e


def extract_text(filename: str, data: bytes) -> str:
    name = filename.lower()
    if name.endswith(".pdf"):
        text = extract_text_from_pdf(data)
    elif name.endswith(".docx"):
        text = extract_text_from_docx(data)
    else:
        raise ResumeParseError("Unsupported file type (only PDF and DOCX)")
    text = text.replace("\x00", "").strip()[:MAX_TEXT_CHARS]
    if len(text) < 30:
        raise ResumeParseError("No extractable text found (scanned or empty file?)")
    return text


def split_sections(text: str) -> Dict[str, str]:
    lookup = {a: k for k, v in SECTION_NAMES.items() for a in v}
    sections: Dict[str, List[str]] = {"header": []}
    current = "header"
    for line in text.splitlines():
        key = line.strip().rstrip(":").lower()
        if key in lookup and len(line.strip()) < 40:
            current = lookup[key]
            sections.setdefault(current, [])
            continue
        sections.setdefault(current, []).append(line)
    return {k: "\n".join(v).strip() for k, v in sections.items()}


EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
PHONE_RE = re.compile(r"(\+?\d[\d\s().-]{8,}\d)")


def extract_name(text: str, email: str = "") -> str:
    for line in text.splitlines()[:6]:
        l = line.strip()
        if not l or "@" in l or any(ch.isdigit() for ch in l):
            continue
        words = l.split()
        if 1 < len(words) <= 4 and all(w[0].isalpha() and (w[0].isupper() or w.isupper()) for w in words) and len(l) < 40:
            return l.title() if l.isupper() else l
    if email:
        local = email.split("@")[0]
        return " ".join(p.capitalize() for p in re.split(r"[._-]+", local) if p.isalpha()) or "Unknown"
    return "Unknown"


MONTHS = {m: i + 1 for i, m in enumerate(["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"])}
_DATE = r"(?:(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?,?\s+)?(\d{4})"
RANGE_RE = re.compile(rf"{_DATE}\s*(?:-|–|—|to)\s*(?:{_DATE}|(present|current|now|ongoing))", re.I)


def estimate_experience_years(exp_text: str, today: Optional[date] = None) -> float:
    """Sum date ranges in the experience section (merging overlaps). Falls back to 'X years' statements."""
    today = today or date.today()
    spans = []
    for m in RANGE_RE.finditer(exp_text):
        m1, y1, m2, y2, cur = m.group(1), m.group(2), m.group(3), m.group(4), m.group(5)
        start = int(y1) + (MONTHS.get(m1.lower()[:3], 1) - 1) / 12 if m1 else int(y1)
        if cur:
            end = today.year + today.month / 12  # inclusive of the current month
        elif y2:
            end = int(y2) + MONTHS.get(m2.lower()[:3], 12) / 12 if m2 else int(y2) + 1  # end of the stated month
        else:
            continue
        if 1980 <= start <= end <= today.year + 1:
            spans.append((start, end))
    spans.sort()
    total, cur_end = 0.0, None
    cur_start = None
    for s, e in spans:
        if cur_end is None or s > cur_end:
            if cur_end is not None:
                total += cur_end - cur_start
            cur_start, cur_end = s, e
        else:
            cur_end = max(cur_end, e)
    if cur_end is not None:
        total += cur_end - cur_start
    if total == 0:
        stated = [float(x) for x in re.findall(r"(\d+(?:\.\d+)?)\+?\s*years?", exp_text, re.I)]
        total = max(stated) if stated else 0.0
    return round(min(total, 45.0), 1)


def detect_education(text: str) -> List[Dict[str, str]]:
    levels = [
        ("phd", r"ph\.?d|doctorate"),
        ("masters", r"master|m\.tech|m\.?sc|m\.s\b|mba|mca"),
        ("bachelors", r"bachelor|b\.tech|b\.e\b|b\.?sc|bca|b\.s\b"),
        ("diploma", r"diploma"),
    ]
    out = []
    for line in text.splitlines():
        for level, pat in levels:
            if re.search(pat, line, re.I):
                out.append({"level": level, "detail": line.strip()[:160]})
                break
    return out[:5]


def _bullets(section: str, limit: int = 12) -> List[str]:
    items = [re.sub(r"^[\-\u2022•*▪]\s*", "", l.strip()) for l in section.splitlines() if l.strip()]
    return items[:limit]


def parse_resume(filename: str, data: bytes) -> Dict:
    text = extract_text(filename, data)
    sections = split_sections(text)
    email_m = EMAIL_RE.search(text)
    email = email_m.group(0) if email_m else ""
    phone_m = PHONE_RE.search(text)
    phone = phone_m.group(1).strip() if phone_m else ""
    exp_text = sections.get("experience", "")
    return {
        "name": extract_name(text, email),
        "email": email,
        "phone": phone,
        "text": text,
        "skills": extract_skills(text),
        "education": detect_education(sections.get("education", "") or text),
        "experience": {
            "years": estimate_experience_years(exp_text) if exp_text else estimate_experience_years(text),
            "text": exp_text[:3000],
            "entries": _bullets(exp_text),
            "has_section": bool(exp_text),
        },
        "projects": _bullets(sections.get("projects", ""), 8),
        "certifications": _bullets(sections.get("certifications", ""), 8),
        "sections": sections,
    }
