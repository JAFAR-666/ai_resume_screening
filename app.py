from flask import Flask, render_template, request, redirect, session
from flask_mail import Mail
from database.db import db
from database.models import Candidate
from auth import register_company, login_company
from preprocessing.resume_parser import extract_text
from preprocessing.jd_parser import parse_jd
from ai_engine.skill_extractor import extract_skills
from ai_engine.experience_extractor import extract_experience
from ai_engine.bert_matcher import semantic_score
from email_service import send_email
import os

# ---------------- APP SETUP ----------------
app = Flask(__name__)
app.secret_key = "secret123"

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///app.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

# -------- EMAIL CONFIG (USE APP PASSWORD) --------
app.config["MAIL_SERVER"] = "smtp.gmail.com"
app.config["MAIL_PORT"] = 587
app.config["MAIL_USE_TLS"] = True
app.config["MAIL_USERNAME"] = "yourgmail@gmail.com"   # change
app.config["MAIL_PASSWORD"] = "your_app_password"     # change

mail = Mail(app)
db.init_app(app)

with app.app_context():
    db.create_all()

# ---------------- LOGIN ----------------
@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")

        company = login_company(email, password)
        if company:
            session["company_id"] = company.id
            return redirect("/dashboard")

        return "Invalid login credentials"

    return render_template("login.html")

# ---------------- REGISTER ----------------
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        register_company(
            request.form["name"],
            request.form["email"],
            request.form["password"]
        )
        return redirect("/")

    return render_template("register.html")

# ---------------- DASHBOARD ----------------
@app.route("/dashboard", methods=["GET", "POST"])
def dashboard():
    if "company_id" not in session:
        return redirect("/")

    if request.method == "POST":
        jd_text = parse_jd(request.form.get("jd"))

        for file in request.files.getlist("resumes"):
            path = os.path.join("data/resumes", file.filename)
            file.save(path)

            resume_text = extract_text(path)

            skills = extract_skills(resume_text)
            experience = extract_experience(resume_text)
            bert_score = semantic_score(resume_text, jd_text)

            final_score = (0.5 * len(skills)) + (0.3 * experience) + (0.2 * bert_score)
            status = "Shortlisted" if final_score >= 1 else "Rejected"

            candidate = Candidate(
                job_id=1,
                email=file.filename,  # placeholder (can replace with real email later)
                score=final_score,
                status=status
            )

            db.session.add(candidate)

        db.session.commit()

    # Always send Candidate objects to template
    results = Candidate.query.all()
    return render_template("dashboard.html", results=results)

# ---------------- SEND EMAILS ----------------
@app.route("/send-emails")
def send_emails():
    if "company_id" not in session:
        return redirect("/")

    candidates = Candidate.query.all()

    for c in candidates:
        try:
            send_email(
                mail,
                c.email,   # replace with real email later
                "Application Status",
                f"Your application status is: {c.status}"
            )
        except Exception as e:
            print("Email failed:", e)

    return redirect("/dashboard")

# ---------------- LOGOUT ----------------
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

# ---------------- RUN APP ----------------
if __name__ == "__main__":
    app.run(debug=True)
