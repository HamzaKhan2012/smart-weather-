from flask import Blueprint, render_template, request
from sqlalchemy import text
from sqlalchemy.exc import OperationalError

from db import engine


bp = Blueprint("dashboard", __name__)


@bp.get("/")
def index():
    try:
        with engine.connect() as connection:
            locations = connection.execute(
                text("SELECT id, name, timezone FROM locations WHERE is_active=TRUE ORDER BY name")
            ).mappings().all()
            location_id = request.args.get("location_id", type=int)
            if not location_id and locations:
                location_id = locations[0]["id"]

            if location_id not in {location["id"] for location in locations}:
                return render_template("dashboard.html", locs=locations, empty=True)

            current = connection.execute(
                text(
                    """SELECT o.observed_at, o.temperature_c, o.humidity_percent,
                              o.wind_speed_kmh, o.pressure_hpa
                       FROM observations o
                       JOIN data_sources s ON s.id=o.source_id
                       WHERE o.location_id=:location_id AND o.quality_flag=0 AND s.is_active=TRUE
                       ORDER BY o.observed_at DESC, s.priority
                       LIMIT 1"""
                ),
                {"location_id": location_id},
            ).mappings().first()

            daily = connection.execute(
                text(
                    """SELECT d.valid_date, d.temp_min_c, d.temp_max_c,
                              d.precipitation_probability_max
                       FROM daily_forecasts d
                       JOIN model_versions m ON m.id=d.model_version_id
                       WHERE d.location_id=:location_id
                         AND m.model_type='provider_nwp'
                         AND d.issued_at=(SELECT MAX(issued_at)
                                          FROM daily_forecasts
                                          WHERE location_id=:location_id)
                         AND d.valid_date>=UTC_DATE()
                       ORDER BY d.valid_date
                       LIMIT 7"""
                ),
                {"location_id": location_id},
            ).mappings().all()

            alerts = connection.execute(
                text(
                    """SELECT title, severity, description, issued_at
                       FROM weather_alerts
                       WHERE location_id=:location_id AND status='active'
                       ORDER BY issued_at DESC
                       LIMIT 5"""
                ),
                {"location_id": location_id},
            ).mappings().all()

        return render_template(
            "dashboard.html",
            locs=locations,
            loc=next((location for location in locations if location["id"] == location_id), None),
            loc_id=location_id,
            cur=current,
            daily=daily,
            alerts=alerts,
        )
    except OperationalError:
        return render_template(
            "dashboard.html",
            locs=[],
            loc=None,
            loc_id=None,
            cur=None,
            daily=[],
            alerts=[],
            empty=True,
        )
