def absolute_error(forecast, observed):
    if forecast is None or observed is None:
        return None
    return forecast - observed
