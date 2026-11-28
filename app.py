import os
from zoneinfo import ZoneInfo

from flask import Flask, render_template
from flask_wtf.csrf import CSRFProtect

from config import Config
from app_login import login_manager
from routes.dashboard import bp as dashboard_bp
from routes.forecast import bp as forecast_bp
from routes.history import bp as history_bp
from routes.alerts import bp as alerts_bp
from routes.locations import bp as locations_bp
from routes.auth import bp as auth_bp
from routes.api import bp as api_bp


def local_time(value, timezone):
    if value is None:
        return "-"
    try:
        zoned = value.replace(tzinfo=ZoneInfo("UTC")).astimezone(ZoneInfo(timezone))
        return zoned.strftime("%d %b %Y %H:%M")
    except (TypeError, ValueError):
        return str(value)


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    app.jinja_env.filters["local"] = local_time

    CSRFProtect(app)
    login_manager.init_app(app)

    app.register_blueprint(dashboard_bp)
    app.register_blueprint(forecast_bp)
    app.register_blueprint(history_bp)
    app.register_blueprint(alerts_bp)
    app.register_blueprint(locations_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(api_bp)

    @app.get("/health")
    def health():
        from db import database_available
        return {"status": "ok" if database_available() else "database-unavailable"}

    @app.errorhandler(404)
    def not_found(error):
        return render_template("error.html", code=404, msg="Page not found"), 404

    @app.errorhandler(403)
    def forbidden(error):
        return render_template("error.html", code=403, msg="Forbidden"), 403

    return app


app = create_app()

if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=int(os.getenv("PORT", "5000")),
        debug=os.getenv("FLASK_DEBUG") == "1",
    )
