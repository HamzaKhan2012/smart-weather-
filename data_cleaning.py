def quality_flag(row):
    if row.get("temperature_c") is not None and not -80 <= row["temperature_c"] <= 60:
        return 1
    if row.get("humidity_percent") is not None and not 0 <= row["humidity_percent"] <= 100:
        return 1
    if row.get("wind_speed_kmh") is not None and row["wind_speed_kmh"] < 0:
        return 1
    if row.get("precipitation_mm") is not None and row["precipitation_mm"] < 0:
        return 1
    return 0
