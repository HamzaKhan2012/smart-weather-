from job_runner import job_run


def run():
    with job_run("train_model"):
        raise NotImplementedError("Implement feature engineering and model training")


if __name__ == "__main__":
    run()
