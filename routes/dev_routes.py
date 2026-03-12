from flask import Blueprint

dev_routes = Blueprint("dev_routes", __name__)


@dev_routes.route("/api/dev/test")
def test_dev():
    return {"message": "Developer route working"}