"""Rule-based skill extraction with a synonym taxonomy (canonical name -> aliases)."""
import re
from typing import Dict, List

SKILL_TAXONOMY: Dict[str, List[str]] = {
    "Python": ["python", "python3"],
    "SQL": ["sql", "mysql", "postgresql", "postgres", "sqlite", "t-sql"],
    "Machine Learning": ["machine learning", "ml", "supervised learning", "unsupervised learning", "predictive modeling", "predictive modelling"],
    "Deep Learning": ["deep learning", "neural networks", "neural network", "cnn", "rnn", "lstm", "transformers"],
    "NLP": ["nlp", "natural language processing", "text mining", "language models", "text classification"],
    "Computer Vision": ["computer vision", "image classification", "object detection", "opencv"],
    "PyTorch": ["pytorch", "torch"],
    "TensorFlow": ["tensorflow", "keras"],
    "Scikit-learn": ["scikit-learn", "sklearn", "scikit learn"],
    "Pandas": ["pandas"],
    "NumPy": ["numpy"],
    "FastAPI": ["fastapi"],
    "Flask": ["flask"],
    "Django": ["django"],
    "REST APIs": ["rest api", "rest apis", "restful", "restful api", "restful apis", "web services", "api development"],
    "React": ["react", "react.js", "reactjs"],
    "TypeScript": ["typescript"],
    "JavaScript": ["javascript", "js", "es6", "node.js", "nodejs"],
    "HTML/CSS": ["html", "css", "html5", "css3"],
    "Tailwind CSS": ["tailwind", "tailwind css", "tailwindcss"],
    "Docker": ["docker", "containerization", "containers", "docker-compose"],
    "Kubernetes": ["kubernetes", "k8s"],
    "AWS": ["aws", "amazon web services", "ec2", "s3", "lambda"],
    "Azure": ["azure", "microsoft azure"],
    "GCP": ["gcp", "google cloud", "google cloud platform"],
    "Git": ["git", "github", "gitlab", "version control"],
    "CI/CD": ["ci/cd", "cicd", "continuous integration", "continuous deployment", "github actions", "jenkins"],
    "Model Deployment": ["model deployment", "mlops", "model serving", "production deployment", "deployed models", "deploying models"],
    "Data Analysis": ["data analysis", "data analytics", "exploratory data analysis", "eda", "data wrangling", "data cleaning"],
    "Data Visualization": ["data visualization", "data visualisation", "matplotlib", "seaborn", "tableau", "power bi", "plotly"],
    "Statistics": ["statistics", "statistical analysis", "hypothesis testing", "probability"],
    "Java": ["java"],
    "C++": ["c++"],
    "C": ["c programming"],
    "LangChain": ["langchain"],
    "LLMs": ["llm", "llms", "large language models", "generative ai", "gpt", "rag", "retrieval augmented generation", "retrieval-augmented generation"],
    "Spark": ["spark", "pyspark", "apache spark"],
    "Hadoop": ["hadoop"],
    "MongoDB": ["mongodb", "nosql"],
    "Linux": ["linux", "bash", "shell scripting"],
    "Agile": ["agile", "scrum"],
    "Testing": ["pytest", "unit testing", "unit tests", "test-driven", "tdd", "jest", "vitest"],
    "Communication": ["communication skills", "stakeholder communication", "presentation skills"],
}

_ALIAS_TO_CANON: Dict[str, str] = {}
for canon, aliases in SKILL_TAXONOMY.items():
    _ALIAS_TO_CANON[canon.lower()] = canon
    for a in aliases:
        _ALIAS_TO_CANON[a.lower()] = canon


def _pattern(alias: str) -> re.Pattern:
    esc = re.escape(alias)
    return re.compile(rf"(?<![A-Za-z0-9+#]){esc}(?![A-Za-z0-9+#])", re.IGNORECASE)


_PATTERNS = {alias: _pattern(alias) for alias in _ALIAS_TO_CANON}


def normalize_skill(skill: str) -> str:
    s = skill.strip()
    return _ALIAS_TO_CANON.get(s.lower(), s)


def extract_skills(text: str) -> List[str]:
    """Return canonical skills found in text (exact or synonym match)."""
    found = []
    for alias, pat in _PATTERNS.items():
        if len(alias) <= 2 and alias not in ("ml", "js", "c"):
            continue
        if alias == "c":
            continue
        if pat.search(text):
            canon = _ALIAS_TO_CANON[alias]
            if canon not in found:
                found.append(canon)
    return found


_REQ_HEAD = re.compile(r"(required|requirements|must have|must-have|qualifications|what you.ll need|minimum)", re.I)
_PREF_HEAD = re.compile(r"(preferred|nice to have|nice-to-have|bonus|plus|good to have|desirable)", re.I)


def split_required_preferred(jd_text: str) -> Dict[str, List[str]]:
    """Section-aware split: skills under 'preferred / nice to have' headings are preferred, others required."""
    required, preferred = [], []
    mode = "required"
    for line in jd_text.splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        is_bullet = stripped[0] in "-\u2022*\u25aa\u00b7" or bool(re.match(r"\d+[.)]\s", stripped))
        is_heading = (not is_bullet) and len(stripped) < 70 and (
            stripped.endswith(":") or (stripped.isupper() and len(stripped.split()) >= 2) or stripped.startswith("#"))
        if is_heading:
            if _PREF_HEAD.search(stripped):
                mode = "preferred"
            else:
                mode = "required"
        for sk in extract_skills(stripped):
            target = preferred if mode == "preferred" else required
            if sk not in required and sk not in preferred:
                target.append(sk)
    return {"required": required, "preferred": preferred}


_EXP_PATTERNS = [
    re.compile(r"(\d+(?:\.\d+)?)\s*\+?\s*(?:-|to)?\s*(?:\d+)?\s*\+?\s*years?", re.I),
]


def extract_required_experience(jd_text: str) -> float:
    vals = []
    for m in re.finditer(r"(\d+(?:\.\d+)?)\s*\+?\s*(?:-\s*\d+\s*)?years?", jd_text, re.I):
        vals.append(float(m.group(1)))
    return min(vals) if vals else 0.0


def extract_required_education(jd_text: str) -> str:
    t = jd_text.lower()
    if re.search(r"ph\.?d|doctorate", t):
        return "phd"
    if re.search(r"master|m\.tech|m\.s\b|msc|mba", t):
        return "masters"
    if re.search(r"bachelor|b\.tech|b\.e\b|b\.sc|bsc|degree", t):
        return "bachelors"
    return ""
