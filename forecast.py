from flask import Blueprint, render_template, request
from sqlalchemy import text

from db import engine


bp = Blueprint("forecast", __name__)


def get_location(connection):
    locations = connection.execute(
        text("SELECT id, name, timezone FROM locations WHERE is_active=TRUE ORDER BY name")
    ).mappings().all()
    location_id = request.args.get("location_id", type=int)
    if not location_id and locations:
        location_id = locations[0]["id"]
    location = next((item for item in locations if item["id"] == location_id), None)
    return locations, location


@bp.get("/forecast")
def index():
    with engine.connect() as connection:
        locations, location = get_location(connection)
        if not location:
            return render_template("forecast.html", locs=locations, loc=None)

        hourly = connection.execute(
            text(
                """SELECT f.valid_at, f.lead_minutes/60 AS lead_h,
                          f.temperature_c, f.humidity_percent, f.wind_speed_kmh,
                          f.precipitation_probability, f.precipitation_mm,
                          m.model_name, m.model_type
                   FROM forecasts f
                   JOIN model_versions m ON m.id=f.model_version_id
                   WHERE f.location_id=:location_id
                     AND m.model_type='ml' AND m.is_active=TRUE
                     AND f.issued_at=(SELECT MAX(issued_at)
                                      FROM forecasts f2
                                      WHERE f2.location_id=:location_id
                                        AND f2.model_version_id=f.model_version_id)
                   ORDER BY f.valid_at"""
            ),
            {"location_id": location["id"]},
        ).mappings().all()

        daily = connection.execute(
            text(
                """SELECT d.valid_date, d.temp_min_c, d.temp_max_c,
                          d.precipitation_sum_mm, d.precipitation_probability_max,
                          m.model_name, m.model_type, d.issued_at
                   FROM daily_forecasts d
                   JOIN model_versions m ON m.id=d.model_version_id
                   WHERE d.location_id=:location_id
                     AND d.issued_at=(SELECT MAX(issued_at)
                                      FROM daily_forecasts
                                      WHERE location_id=:location_id)
                   ORDER BY d.valid_date, m.model_type"""
            ),
            {"location_id": location["id"]},
        ).mappings().all()

    return render_template(
        "forecast.html",
        locs=locations,
        loc=location,
        hourly=hourly,
        daily=daily,
    )


@bp.get("/model-evaluation")
def evaluation():
    split = request.args.get("split", "test")
    if split not in ("validation", "test", "live"):
        split = "test"

    with engine.connect() as connection:
        locations, location = get_location(connection)
        rows = connection.execute(
            text(
                """SELECT mv.model_name, mv.version, mv.model_type,
                          mm.target_variable, mm.horizon_hours, mm.sample_count,
                          mm.mae, mm.rmse, mm.bias, mm.skill_score, mm.brier_score,
                          baseline.model_name AS vs_baseline
                   FROM model_metrics mm
                   JOIN model_versions mv ON mv.id=mm.model_version_id
                   LEFT JOIN model_versions baseline
                     ON baseline.id=mm.baseline_model_version_id
                   WHERE mm.location_id=:location_id AND mm.eval_split=:split
                   ORDER BY mm.target_variable, mm.horizon_hours, mv.model_name"""
            ),
            {"location_id": location["id"] if location else 0, "split": split},
        ).mappings().all()

    return render_template(
        "model_metrics.html",
        locs=locations,
        loc=location,
        rows=rows,
        split=split,
    )
