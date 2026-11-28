from job_runner import job_run


def run():
    with job_run("verify_forecasts"):
        raise NotImplementedError("Implement nearest-observation forecast verification")


if __name__ == "__main__":
    run()
