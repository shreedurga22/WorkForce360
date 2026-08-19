from flask import Flask, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager

from config import Config
from models import db
from routes.auth import auth_bp
from routes.employees import employees_bp
from routes.attendance import attendance_bp
from routes.dashboard import dashboard_bp


def _ensure_audit_columns():
    inspector = db.inspect(db.engine)
    for table_name in ("users", "attendance"):
        columns = {column["name"] for column in inspector.get_columns(table_name)}
        if "updated_at" not in columns:
            db.session.execute(db.text(f"ALTER TABLE {table_name} ADD COLUMN updated_at DATETIME"))
    db.session.commit()


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    CORS(app)  # allow the React dev server to call this API
    db.init_app(app)
    jwt = JWTManager(app)

    @jwt.unauthorized_loader
    def handle_missing_token(_error):
        return jsonify({"error": "authentication required"}), 401

    @jwt.invalid_token_loader
    def handle_invalid_token(_error):
        return jsonify({"error": "invalid authentication token"}), 401

    @jwt.expired_token_loader
    def handle_expired_token(_jwt_header, _jwt_payload):
        return jsonify({"error": "authentication token expired"}), 401

    app.register_blueprint(auth_bp)
    app.register_blueprint(employees_bp)
    app.register_blueprint(attendance_bp)
    app.register_blueprint(dashboard_bp)

    @app.route("/api/health", methods=["GET"])
    def health():
        return jsonify({"status": "ok"}), 200

    with app.app_context():
        db.create_all()
        _ensure_audit_columns()

    return app


app = create_app()


if __name__ == "__main__":
    app.run(debug=True, port=5000)
