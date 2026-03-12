from flask import Blueprint

admin_routes = Blueprint("admin_routes", __name__)


@admin_routes.route("/api/admin/test")
def test_admin():
    return {"message": "Admin route working"}