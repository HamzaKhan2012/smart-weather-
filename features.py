import pandas as pd


def build_hourly_features(frame):
    frame = frame.sort_values("observed_at").copy()
    frame["hour"] = frame["observed_at"].dt.hour
    frame["day_of_year"] = frame["observed_at"].dt.dayofyear
    for column in ("temperature_c", "humidity_percent", "wind_speed_kmh"):
        if column in frame:
            frame[f"{column}_lag1"] = frame[column].shift(1)
    return frame
