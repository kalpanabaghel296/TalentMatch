"""Generate synthetic resumes (PDF + DOCX) and sample job descriptions. All people are fictional."""
import os
from docx import Document
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "resumes")
JD_DIR = os.path.join(HERE, "job_descriptions")

R = []  # (filename, fmt, name, contact, sections[(title, [lines])])


def add(fn, fmt, name, email, phone, sections):
    R.append((fn, fmt, name, f"{email} | {phone}" if email else "", sections))


add("aarav_mehta.pdf", "pdf", "Aarav Mehta", "aarav.mehta@example.com", "+91 90000 10001", [
    ("Summary", ["Machine learning engineer with 5 years of experience building and deploying NLP and prediction models."]),
    ("Skills", ["Python, SQL, PyTorch, scikit-learn, FastAPI, Docker, AWS, Git, CI/CD, REST APIs, MLOps"]),
    ("Experience", ["ML Engineer - Zentara Analytics (Jan 2021 - Present)",
                    "- Built NLP text classification services in Python and PyTorch serving 2M requests/day",
                    "- Deployed models with Docker on AWS and automated releases through CI/CD pipelines",
                    "- Designed REST APIs with FastAPI and PostgreSQL for model serving",
                    "Data Scientist - Brightleaf Labs (Jun 2019 - Dec 2020)",
                    "- Developed machine learning models for churn prediction using scikit-learn and SQL"]),
    ("Projects", ["- Semantic search engine using transformers and sentence embeddings"]),
    ("Education", ["B.Tech in Computer Science, Fictional Institute of Technology, 2019"]),
    ("Certifications", ["- AWS Certified Machine Learning Specialty"])])
add("priya_nair.docx", "docx", "Priya Nair", "priya.nair@example.com", "+91 90000 10002", [
    ("Summary", ["NLP engineer focused on large language models and production ML systems."]),
    ("Skills", ["Python, NLP, LLMs, LangChain, PyTorch, TensorFlow, Docker, Git, SQL, FastAPI, Machine Learning, Deep Learning"]),
    ("Experience", ["NLP Engineer - Lexiq AI (Mar 2022 - Present)",
                    "- Fine-tuned transformer models for document classification and retrieval augmented generation",
                    "- Built FastAPI microservices and deployed models using Docker",
                    "Junior ML Engineer - Pixelwave (Jul 2020 - Feb 2022)",
                    "- Trained deep learning models with TensorFlow and PyTorch; wrote SQL pipelines"]),
    ("Education", ["M.Tech in Artificial Intelligence, Fictional Institute of Technology, 2020"]),
    ("Certifications", ["- Deep Learning Specialization"])])
add("rohan_verma.pdf", "pdf", "Rohan Verma", "rohan.verma@example.com", "+91 90000 10003", [
    ("Skills", ["Python, SQL, Pandas, NumPy, scikit-learn, Tableau, Excel, Statistics"]),
    ("Experience", ["Data Analyst - Northwind Retail (Aug 2021 - Present)",
                    "- Performed data analysis and built regression models with scikit-learn",
                    "- Created dashboards in Tableau and SQL reports for business teams",
                    "Business Analyst Intern - Orbit Co (Jan 2021 - Jul 2021)"]),
    ("Education", ["B.Sc in Statistics, Fictional University, 2021"])])
add("sneha_kulkarni.docx", "docx", "Sneha Kulkarni", "sneha.k@example.com", "+91 90000 10004", [
    ("Summary", ["Applied researcher who trains neural classifiers and language models to predict customer behaviour."]),
    ("Skills", ["Python programming, statistical modelling, gradient boosting, neural networks, text mining, data wrangling, Keras"]),
    ("Experience", ["Research Associate - Fictional Institute of Data Science (Aug 2020 - Present)",
                    "- Designed predictive modeling pipelines for text mining of support tickets",
                    "- Trained neural networks and language models for intent detection; reported results to stakeholders"]),
    ("Education", ["Master of Science in Data Science, Fictional University, 2020"])])
add("kabir_singh.pdf", "pdf", "Kabir Singh", "kabir.singh@example.com", "+91 90000 10005", [
    ("Skills", ["JavaScript, TypeScript, React, Node.js, HTML, CSS, Tailwind CSS, Git, MongoDB"]),
    ("Experience", ["Frontend Developer - Webcraft Studio (Feb 2020 - Present)",
                    "- Built responsive React and TypeScript web applications",
                    "- Integrated REST APIs and wrote unit tests with Jest"]),
    ("Education", ["B.E in Information Technology, Fictional College of Engineering, 2019"])])
add("ananya_iyer.docx", "docx", "Ananya Iyer", "ananya.iyer@example.com", "+91 90000 10006", [
    ("Skills", ["Python, Machine Learning, TensorFlow, Pandas, NumPy, SQL, Git"]),
    ("Projects", ["- Sentiment analysis of product reviews using NLP and scikit-learn",
                  "- Image classifier built with TensorFlow and Keras on a public dataset"]),
    ("Experience", ["Machine Learning Intern - Datanest (May 2024 - Jul 2024)",
                    "- Cleaned datasets with Pandas and trained baseline models"]),
    ("Education", ["B.Tech in Computer Science (Artificial Intelligence), Fictional University, expected 2025"])])
add("vikram_joshi.pdf", "pdf", "Vikram Joshi", "vikram.joshi@example.com", "+91 90000 10007", [
    ("Skills", ["Java, Spring Boot, SQL, MySQL, Git, Agile, Linux"]),
    ("Experience", ["Backend Developer - Finedge Systems (Apr 2018 - Present)",
                    "- Developed Java services and MySQL schemas for payment processing",
                    "- Participated in Agile sprints and code reviews"]),
    ("Education", ["B.E in Computer Engineering, Fictional College of Engineering, 2018"])])
add("meera_reddy.docx", "docx", "Meera Reddy", "meera.reddy@example.com", "+91 90000 10008", [
    ("Summary", ["Senior machine learning engineer with 8 years of experience leading MLOps and model deployment."]),
    ("Skills", ["Python, SQL, Machine Learning, Deep Learning, PyTorch, scikit-learn, Docker, Kubernetes, AWS, CI/CD, MLOps, FastAPI, Spark"]),
    ("Experience", ["Lead ML Engineer - Quantara (Jan 2019 - Present)",
                    "- Led a team deploying machine learning models on Kubernetes and AWS with CI/CD",
                    "- Built Spark pipelines and REST APIs serving production models",
                    "ML Engineer - Cloudyard (Jun 2016 - Dec 2018)",
                    "- Developed recommendation models in Python and SQL"]),
    ("Education", ["Master of Technology in Computer Science, Fictional Institute of Technology, 2016"]),
    ("Certifications", ["- Certified Kubernetes Administrator"])])
add("arjun_das.pdf", "pdf", "Arjun Das", "arjun.das@example.com", "+91 90000 10009", [
    ("Skills", ["R, Statistics, Tableau, Power BI, SQL, Excel, hypothesis testing, data visualization"]),
    ("Experience", ["Statistician - Healthmetrics (Jul 2019 - Present)",
                    "- Performed statistical analysis and built dashboards in Power BI",
                    "- Wrote SQL queries for reporting and used basic Python for data cleaning"]),
    ("Education", ["Master of Science in Statistics, Fictional University, 2019"])])
add("ishita_gupta.docx", "docx", "Ishita Gupta", "ishita.gupta@example.com", "+91 90000 10010", [
    ("Skills", ["Python, PyTorch, OpenCV, Computer Vision, Deep Learning, Docker, Git, NumPy"]),
    ("Experience", ["Computer Vision Engineer - Visionary Robotics (Jun 2022 - Present)",
                    "- Built object detection models with PyTorch and OpenCV for warehouse robots",
                    "- Containerised inference services using Docker"]),
    ("Education", ["B.Tech in Electronics and Computer Engineering, Fictional University, 2022"])])
add("dev_malhotra.pdf", "pdf", "Dev Malhotra", "dev.malhotra@example.com", "+91 90000 10011", [
    ("Skills", ["Docker, Kubernetes, AWS, CI/CD, Jenkins, Linux, Git, Bash, Terraform"]),
    ("Experience", ["DevOps Engineer - Cloudbase Technologies (Mar 2019 - Present)",
                    "- Managed Kubernetes clusters on AWS and built CI/CD pipelines with Jenkins",
                    "- Containerised microservices with Docker"]),
    ("Education", ["B.Tech in Information Technology, Fictional University, 2018"])])
add("tara_bose.docx", "docx", "Tara Bose", "", "", [
    ("Summary", ["Enthusiastic learner interested in data and AI. Looking for opportunities to grow."]),
    ("Skills", ["Python, teamwork, curiosity"])])


def write_pdf(path, name, contact, sections):
    ss = getSampleStyleSheet()
    doc = SimpleDocTemplate(path, pagesize=A4, title=f"Resume - {name}")
    story = [Paragraph(name, ss["Title"])]
    if contact:
        story.append(Paragraph(contact, ss["Normal"]))
    for title, lines in sections:
        story += [Spacer(1, 8), Paragraph(title, ss["Heading2"])]
        story += [Paragraph(l.replace("&", "&amp;"), ss["Normal"]) for l in lines]
    doc.build(story)


def write_docx(path, name, contact, sections):
    d = Document()
    d.add_heading(name, 0)
    if contact:
        d.add_paragraph(contact)
    for title, lines in sections:
        d.add_heading(title, 2)
        for l in lines:
            d.add_paragraph(l)
    d.save(path)


JDS = {
"ai_ml_engineer.txt": """AI / Machine Learning Engineer

About the role:
We are looking for a Machine Learning Engineer to design, train and deploy models that power our recommendation and language products.

Requirements:
- Bachelor's degree in Computer Science or a related field
- 3+ years of experience building machine learning systems
- Strong Python and SQL skills
- Experience with PyTorch or TensorFlow and scikit-learn
- Experience with NLP or deep learning
- Experience with model deployment, Docker and REST APIs

Nice to have:
- Experience with AWS or other cloud platforms
- Knowledge of CI/CD and MLOps practices
- Experience with FastAPI
""",
"fullstack_developer.txt": """Full-Stack Developer

About the role:
Join our product team to build web applications used by thousands of recruiters every day.

Requirements:
- Bachelor's degree in Computer Science or equivalent
- 2+ years of experience in web development
- Proficiency in React and TypeScript
- Experience building REST APIs with Python (FastAPI, Flask or Django)
- Solid knowledge of SQL databases
- Familiarity with Git and Docker

Preferred:
- Experience with Tailwind CSS
- Experience with AWS
- Experience with unit testing and CI/CD
""",
"data_analyst.txt": """Data Analyst

About the role:
Turn business questions into insight. You will analyse data, build dashboards and present findings to stakeholders.

Requirements:
- Bachelor's degree in Statistics, Mathematics, Computer Science or related field
- 2+ years of experience in data analysis
- Strong SQL and Python (Pandas) skills
- Experience with data visualization tools such as Tableau or Power BI
- Solid understanding of statistics

Nice to have:
- Experience with scikit-learn or predictive modelling
- Excellent communication skills
""",
}

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(JD_DIR, exist_ok=True)
    for fn, fmt, name, contact, secs in R:
        (write_pdf if fmt == "pdf" else write_docx)(os.path.join(OUT, fn), name, contact, secs)
    for fn, txt in JDS.items():
        open(os.path.join(JD_DIR, fn), "w").write(txt)
    d = Document()
    for para in JDS["ai_ml_engineer.txt"].split("\n"):
        d.add_paragraph(para)
    d.save(os.path.join(JD_DIR, "ai_ml_engineer.docx"))
    print(f"Generated {len(R)} resumes and {len(JDS)} job descriptions (+1 DOCX JD)")
