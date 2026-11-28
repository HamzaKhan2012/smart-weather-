from job_runner import job_run


def run():
    with job_run("collect_weather"):
        raise NotImplementedError("Implement provider collection using services/weather_provider.py")


if __name__ == "__main__":
    run()
