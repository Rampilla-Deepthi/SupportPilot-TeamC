import re
from flask import Blueprint, jsonify, request
from flask_jwt_extended import (create_access_token, jwt_required,
                                set_access_cookies, unset_jwt_cookies)
from sqlalchemy.exc import IntegrityError
from database.db import db
from database.models import User

bp = Blueprint("auth", __name__, url_prefix="/api/auth")

def _body():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return {}
    return {k: v for k, v in data.items() if isinstance(v, str)}

def _signed_in(user, status=200):
    token = create_access_token(identity=str(user.id),
                                additional_claims={"role": user.role, "name": user.name})
    response = jsonify(redirect="/overview")
    set_access_cookies(response, token)
    return response, status

@bp.post("/register")
def register():
    data, errors = _body(), {}
    name = data.get("name", "").strip()
    email = data.get("email", "").strip().lower()
    password = data.get("password", "")
    if not 2 <= len(name) <= 100:
        errors["name"] = "Enter your full name (2 to 100 characters)."
    if len(email) > 150 or not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        errors["email"] = "Enter a valid email address."
    if len(password) < 8 or not (re.search(r"[A-Za-z]", password) and re.search(r"\d", password)):
        errors["password"] = "Use 8 or more characters with a letter and a number."
    if data.get("confirm") != password:
        errors["confirm"] = "Passwords do not match."
    if errors:
        return jsonify(errors=errors), 400
    user = User(name=name, email=email)  # always a customer
    user.set_password(password)
    db.session.add(user)
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify(errors={"email": "This email is already registered. Log in instead."}), 409
    return _signed_in(user, 201)

@bp.post("/login")
def login():
    data = _body()
    user = User.query.filter_by(email=data.get("email", "").strip().lower()).first()
    if not user or not user.check_password(data.get("password", "")):
        return jsonify(errors={"form": "Email or password is incorrect."}), 401
    return _signed_in(user)

@bp.post("/logout")
@jwt_required()
def logout():
    response = jsonify(redirect="/login")
    unset_jwt_cookies(response)
    return response
