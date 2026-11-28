from contextlib import contextmanager
from datetime import datetime

from sqlalchemy import text

from db import engine


@contextmanager
def job_run(job_name):
    with engine.begin() as connection:
        result = connection.execute(
            text(
                """INSERT INTO job_runs (job_name, status, started_at)
                   VALUES (:job_name, 'running', :started_at)"""
            ),
            {"job_name": job_name, "started_at": datetime.utcnow()},
        )
        job_id = result.lastrowid
    try:
        yield job_id
    except Exception as error:
        with engine.begin() as connection:
            connection.execute(
                text(
                    """UPDATE job_runs
                       SET status='failed', finished_at=:finished_at,
                           error_message=:error_message
                       WHERE id=:job_id"""
                ),
                {
                    "finished_at": datetime.utcnow(),
                    "error_message": str(error)[:1000],
                    "job_id": job_id,
                },
            )
        raise
    else:
        with engine.begin() as connection:
            connection.execute(
                text(
                    """UPDATE job_runs
                       SET status='success', finished_at=:finished_at
                       WHERE id=:job_id"""
                ),
                {"finished_at": datetime.utcnow(), "job_id": job_id},
            )
