from werkzeug.security import generate_password_hash, check_password_hash
from database.models import Company
from database.db import db

def register_company(name, email, password):
    existing = Company.query.filter_by(email=email).first()
    if existing:
        return False

    hashed = generate_password_hash(password)
    company = Company(name=name, email=email, password=hashed)
    db.session.add(company)
    db.session.commit()
    return True

def login_company(email, password):
    company = Company.query.filter_by(email=email).first()
    if not company:
        return None

    if check_password_hash(company.password, password):
        return company

    return None
