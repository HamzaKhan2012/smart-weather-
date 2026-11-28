from flask import Blueprint, flash, redirect, render_template, url_for
from flask_wtf import FlaskForm
from sqlalchemy import text
from wtforms import DecimalField, IntegerField, SelectField, StringField
from wtforms.validators import DataRequired, Length, NumberRange

from db import engine
from routes.auth import admin_required


bp = Blueprint("alerts", __name__)
VARIABLES = [
    "temperature_c",
    "humidity_percent",
    "wind_speed_kmh",
    "precipitation_probability",
    "precipitation_mm",
]


@bp.get("/alerts")
def index():
    with engine.connect() as connection:
        active = connection.execute(
            text(
                """SELECT weather_alerts.*, locations.name AS location
                   FROM weather_alerts
                   JOIN locations ON locations.id=weather_alerts.location_id
                   WHERE status='active'
                   ORDER BY issued_at DESC
                   LIMIT 100"""
            )
        ).mappings().all()
        past = connection.execute(
            text(
                """SELECT weather_alerts.*, locations.name AS location
                   FROM weather_alerts
                   JOIN locations ON locations.id=weather_alerts.location_id
                   WHERE status<> 'active'
                   ORDER BY issued_at DESC
                   LIMIT 100"""
            )
        ).mappings().all()
    return render_template("alerts.html", active=active, past=past)


class RuleForm(FlaskForm):
    name = StringField(validators=[DataRequired(), Length(max=120)])
    variable = SelectField(choices=[(value, value) for value in VARIABLES])
    comparison = SelectField(choices=[("gt", "greater than"), ("lt", "less than")])
    threshold = DecimalField(validators=[DataRequired()])
    max_lead_hours = IntegerField(default=24, validators=[NumberRange(1, 168)])
    severity = SelectField(
        choices=[("info", "info"), ("warning", "warning"), ("severe", "severe")]
    )
