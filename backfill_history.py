from job_runner import job_run


def run():
    with job_run("backfill_history"):
        raise NotImplementedError("Implement provider or CSV backfill using services/weather_provider.py")


if __name__ == "__main__":
    run()
