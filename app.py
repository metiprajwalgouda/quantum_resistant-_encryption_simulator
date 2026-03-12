from flask import Flask, send_from_directory, jsonify
from flask_cors import CORS
import os

from routes.user_routes import user_routes
from routes.file_routes import file_routes
from routes.admin_routes import admin_routes
from routes.dev_routes import dev_routes

app = Flask(__name__)

# FIX: Allow credentials + specific origins so JWT in headers works
CORS(app, resources={r"/api/*": {"origins": "*"}}, supports_credentials=True)

# Register blueprints
app.register_blueprint(user_routes)
app.register_blueprint(file_routes)
app.register_blueprint(admin_routes)
app.register_blueprint(dev_routes)

# ─── Frontend static file serving ────────────────────────────────────────────
FRONTEND_FOLDER = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "../frontend")
)

@app.route("/")
def home():
    return send_from_directory(FRONTEND_FOLDER, "login.html")

@app.route("/register")
def register_page():
    return send_from_directory(FRONTEND_FOLDER, "register.html")

@app.route("/dashboard")
def dashboard_page():
    path = os.path.join(FRONTEND_FOLDER, "dashboard.html")
    if not os.path.exists(path):
        return f"<h2>dashboard.html not found</h2><p>Expected at: <code>{path}</code></p><p>Put your dashboard.html in the <b>frontend/</b> folder.</p>", 404
    return send_from_directory(FRONTEND_FOLDER, "dashboard.html")

@app.route("/admin")
def admin_page():
    return send_from_directory(FRONTEND_FOLDER, "admin.html")

@app.route("/profile")
def profile_page():
    return send_from_directory(FRONTEND_FOLDER, "profile.html")

# Serve any static asset (css, js, etc.) from the frontend folder
@app.route("/<path:filename>")
def frontend_static(filename):
    return send_from_directory(FRONTEND_FOLDER, filename)

# ─── Global error handlers ────────────────────────────────────────────────────
@app.errorhandler(404)
def not_found(e):
    return jsonify({"error": "Route not found"}), 404

@app.errorhandler(500)
def server_error(e):
    return jsonify({"error": "Internal server error"}), 500

if __name__ == "__main__":
    print("\n" + "="*55)
    print(f"  Frontend folder : {FRONTEND_FOLDER}")
    import os as _os
    for f in ["login.html", "dashboard.html", "register.html"]:
        status = "✓ found" if _os.path.exists(_os.path.join(FRONTEND_FOLDER, f)) else "✗ MISSING"
        print(f"  {f:<20} {status}")
    print("="*55 + "\n")
    app.run(debug=True, host="0.0.0.0", port=5000)