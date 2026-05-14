from flask import Flask, redirect, url_for


def create_app():
    app = Flask(__name__)
    app.config["SECRET_KEY"] = "dev-study-key-change-me"

    from app.blueprints.diseases import diseases_bp

    app.register_blueprint(diseases_bp, url_prefix="/doencas")

    @app.get("/")
    def index():
        return redirect(url_for("diseases.index"))

    return app
