def alert_severity(comparison, observed, threshold):
    triggered = observed > threshold if comparison == "gt" else observed < threshold
    return triggered
