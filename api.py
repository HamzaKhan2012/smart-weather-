from flask import Blueprint, abort, jsonify, request
from sqlalchemy import text

from db import engine


bp = Blueprint("api", __name__, url_prefix="/api")


@bp.get("/weather/forecast")
def forecast():
    location_id = request.args.get("location_id", type=int)
    if not location_id:
        abort(400)

    with engine.connect() as connection:
        rows = connection.execute(
            text(
                """SELECT f.valid_at, f.temperature_c, f.humidity_percent,
                          f.wind_speed_kmh, f.precipitation_probability,
                          f.precipitation_mm, m.model_name, m.model_type, f.issued_at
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
            {"location_id": location_id},
        ).mappings().all()

    if not rows:
        return jsonify({"forecast": []})

    forecast = []
    for row in rows:
        forecast.append(
            {
                "valid_at": row["valid_at"].isoformat() + "Z",
                "temperature_c": float(row["temperature_c"]) if row["temperature_c"] is not None else None,
                "humidity_percent": float(row["humidity_percent"]) if row["humidity_percent"] is not None else None,
                "wind_speed_kmh": float(row["wind_speed_kmh"]) if row["wind_speed_kmh"] is not None else None,
                "precipitation_probability": float(row["precipitation_probability"]) if row["precipitation_probability"] is not None else None,
                "precipitation_mm": float(row["precipitation_mm"]) if row["precipitation_mm"] is not None else None,
            }
        )

    return jsonify(
        {
            "issued_at": rows[0]["issued_at"].isoformat() + "Z",
            "model": rows[0]["model_name"],
            "model_type": rows[0]["model_type"],
            "forecast": forecast,
        }
    )


@bp.get("/weather/history")
def history():
    location_id = request.args.get("location_id", type=int)
    if not location_id:
        abort(400)
    hours = min(request.args.get("hours", 48, type=int), 24 * 31)

    with engine.connect() as connection:
        rows = connection.execute(
            text(
                """SELECT observed_at, temperature_c, humidity_percent
                   FROM observations
                   WHERE location_id=:location_id AND quality_flag=0
                     AND observed_at>=UTC_TIMESTAMP()-INTERVAL :hours HOUR
                   ORDER BY observed_at"""
            ),
            {"location_id": location_id, "hours": hours},
        ).mappings().all()

    return jsonify(
        [
            {
                "t": row["observed_at"].isoformat() + "Z",
                "temp": float(row["temperature_c"]) if row["temperature_c"] is not None else None,
                "hum": float(row["humidity_percent"]) if row["humidity_percent"] is not None else None,
            }
            for row in rows
        ]
    )
