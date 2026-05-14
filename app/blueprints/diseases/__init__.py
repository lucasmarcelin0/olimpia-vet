from flask import Blueprint


diseases_bp = Blueprint(
    "diseases",
    __name__,
    template_folder="templates",
    static_folder="static",
)

from app.blueprints.diseases import routes  # noqa: E402,F401
