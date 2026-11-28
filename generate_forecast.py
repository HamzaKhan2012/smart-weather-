from job_runner import job_run


def run():
    with job_run("generate_forecast"):
        raise NotImplementedError("Implement ML and provider forecast generation")


if __name__ == "__main__":
    run()
