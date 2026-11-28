from datetime import datetime, timedelta
from flask import Blueprint, Response, render_template, request
from sqlalchemy import text

from db import engine


bp = Blueprint("history", __name__)
PAGE_SIZE = 100


def parse_date(value, default):
    try:
        return datetime.strptime(value, "%Y-%m-%d")
    except (TypeError, ValueError):
        return default


@bp.get("/history")
def index():
    location_id = request.args.get("location_id", type=int) or 1
    end = parse_date(request.args.get("end"), datetime.utcnow()) + timedelta(days=1)
    start = parse_date(request.args.get("start"), end - timedelta(days=8))
    if (end - start).days > 366:
        start = end - timedelta(days=366)
    page = max(request.args.get("page", 1, type=int), 1)

    with engine.connect() as connection:
        total = connection.execute(
            text(
                """SELECT COUNT(*) FROM observations
                   WHERE location_id=:location_id
                     AND observed_at>=:start AND observed_at<:end"""
            ),
            {"location_id": location_id, "start": start, "end": end},
        ).scalar()
        rows = connection.execute(
            text(
                """SELECT observed_at, temperature_c, humidity_percent, pressure_hpa,
                          wind_speed_kmh, precipitation_mm, quality_flag
                   FROM observations
                   WHERE location_id=:location_id
                     AND observed_at>=:start AND observed_at<:end
                   ORDER BY observed_at DESC
                   LIMIT :limit OFFSET :offset"""
            ),
            {
                "location_id": location_id,
                "start": start,
                "end": end,
                "limit": PAGE_SIZE,
                "offset": (page - 1) * PAGE_SIZE,
            },
        ).mappings().all()

    return render_template(
        "history.html",
        rows=rows,
        page=page,
        pages=(total + PAGE_SIZE - 1) // PAGE_SIZE,
        loc_id=location_id,
        start=start.date(),
        end=(end - timedelta(days=1)).date(),
        total=total,
    )


@bp.get("/history.csv")
def export_csv():
    import csv
    import io

    location_id = request.args.get("location_id", type=int) or 1
    end = datetime.utcnow()
    start = end - timedelta(days=31)
    with engine.connect() as connection:
        rows = connection.execute(
            text(
                """SELECT observed_at, temperature_c, humidity_percent, pressure_hpa,
                          wind_speed_kmh, wind_direction_deg, precipitation_mm
                   FROM observations
                   WHERE location_id=:location_id AND quality_flag=0
                     AND observed_at BETWEEN :start AND :end
                   ORDER BY observed_at"""
            ),
            {"location_id": location_id, "start": start, "end": end},
        ).all()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(
        ["observed_at_utc", "temperature_c", "humidity_percent", "pressure_hpa",
         "wind_speed_kmh", "wind_direction_deg", "precipitation_mm"]
    )
    writer.writerows(rows)
    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=observations.csv"},
    )
