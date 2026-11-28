import numpy as np


def mae(observed, forecast):
    return float(np.mean(np.abs(np.asarray(observed) - np.asarray(forecast))))


def rmse(observed, forecast):
    return float(np.sqrt(np.mean((np.asarray(observed) - np.asarray(forecast)) ** 2)))


def bias(observed, forecast):
    return float(np.mean(np.asarray(forecast) - np.asarray(observed)))
