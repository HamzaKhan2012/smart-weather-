from zoneinfo import ZoneInfo, available_timezones

from flask import Blueprint, flash, redirect, render_template, url_for
from flask_wtf import FlaskForm
from sqlalchemy import text
from wtforms import DecimalField, StringField
from wtforms.validators import DataRequired, Length, NumberRange

from db import engine
from routes.auth import admin_required


bp = Blueprint("locations", __name__, url_prefix="/locations")


class LocationForm(FlaskForm):
    name = StringField(validators=[DataRequired(), Length(max=120)])
    latitude = DecimalField(places=5, validators=[DataRequired(), NumberRange(-90, 90)])
    longitude = DecimalField(places=5, validators=[DataRequired(), NumberRange(-180, 180)])
    timezone = StringField(validators=[DataRequired(), Length(max=60)])


@bp.get("/")
@admin_required
def index():
    with engine.connect() as connection:
        rows = connection.execute(
            text("SELECT * FROM locations ORDER BY name")
        ).mappings().all()
    return render_template("locations.html", rows=rows, form=LocationForm())


@bp.post("/add")
@admin_required
def add():
    form = LocationForm()
    if form.validate_on_submit():
        try:
            ZoneInfo(form.timezone.data)
        except (KeyError, ValueError):
            flash("Invalid IANA timezone.")
        else:
            with engine.begin() as connection:
                connection.execute(
                    text(
                        """INSERT INTO locations (name, latitude, longitude, timezone)
                           VALUES (:name, :latitude, :longitude, :timezone)"""
                    ),
                    {
                        "name": form.name.data,
                        "latitude": float(form.latitude.data),
                        "longitude": float(form.longitude.data),
                        "timezone": form.timezone.data,
                    },
                )
            flash("Location added.")
    else:
        flash("Please check the location fields.")
    return redirect(url_for("locations.index"))


@bp.post("/<int:location_id>/toggle")
@admin_required
def toggle(location_id):
    with engine.begin() as connection:
        connection.execute(
            text("UPDATE locations SET is_active=NOT is_active WHERE id=:location_id"),
            {"location_id": location_id},
        )
    return redirect(url_for("locations.index"))
