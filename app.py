from flask import Flask, redirect, render_template, request, jsonify
from flask_jwt_extended import JWTManager, get_jwt
from config import Config
from database.db import db
from database.models import User
from auth.routes import bp as auth_bp
from analytics.routes import bp as analytics_bp
from tickets.routes import bp as tickets_bp

def create_app(overrides=None):
    app = Flask(__name__)
    app.config.from_object(Config)
    app.config.update(overrides or {})
    db.init_app(app)
    jwt = JWTManager(app)
    app.register_blueprint(auth_bp)
    app.register_blueprint(analytics_bp)
    app.register_blueprint(tickets_bp)

    def denied(*_):
        if request.path.startswith("/api/"):
            return jsonify(errors={"form": "Please log in again."}), 401, 
        return redirect("/login")
    jwt.unauthorized_loader(denied)
    jwt.invalid_token_loader(denied)
    jwt.expired_token_loader(denied)

    @app.get("/")
    def home():
        return redirect("/overview")

    @app.get("/login")
    def login_page():
        return render_template("auth.html", mode="login")

    @app.get("/signup")
    def signup_page():
        return render_template("auth.html", mode="signup")

    @app.context_processor
    def current_user():
        try:
            return {"user": get_jwt()}
        except RuntimeError:
            return {}

    with app.app_context():
        db.create_all()
        email = (app.config.get("ADMIN_EMAIL") or "").strip().lower()
        password = app.config.get("ADMIN_PASSWORD")
        if email and password and not User.query.filter_by(email=email).first():
            admin = User(name="Demo Admin", email=email, role="admin")
            admin.set_password(password)
            db.session.add(admin)
            db.session.commit()
    return app

if __name__ == "__main__":
    create_app().run(debug=False)
