
from datetime import datetime, timedelta

from airflow.providers.standard.operators.bash import BashOperator
from airflow.sdk import DAG

PROJECT_DIR = "/opt/airflow/project"


with DAG(
    dag_id="nyc_taxi_elt_pipeline",
    description=(
        "Automated NYC Taxi ELT pipeline with TLC acquisition, "
        "ingestion, dbt and quality auditing"
    ),
    start_date=datetime(2025, 1, 1),
    schedule="0 8 * * 1",
    catchup=False,
    max_active_runs=1,
    default_args={
        "retries": 2,
        "retry_delay": timedelta(minutes=10),
    },
    tags=[
        "nyc-taxi",
        "elt",
        "dbt",
        "data-quality",
        "automated-acquisition",
    ],
) as dag:

    download_data = BashOperator(
        task_id="download_next_yellow_taxi",
        bash_command=(
            "PYTHONPATH=/opt/airflow/project "
            "python scripts/acquisition/download_next_yellow_taxi.py"
        ),
        cwd=PROJECT_DIR,
    )

    ingest_data = BashOperator(
        task_id="ingest_yellow_taxi_data",
        bash_command=(
            "PYTHONPATH=/opt/airflow/project "
            "python ingestion/load_yellow_taxi.py"
        ),
        cwd=PROJECT_DIR,
    )

    dbt_run = BashOperator(
        task_id="dbt_run",
        bash_command=(
            "/opt/dbt-venv/bin/dbt run "
            "--project-dir /opt/airflow/project/dbt "
            "--profiles-dir /opt/airflow/config/dbt"
        ),
        cwd="/tmp",
    )

    dbt_test = BashOperator(
        task_id="dbt_test",
        bash_command=(
            "/opt/dbt-venv/bin/dbt test "
            "--project-dir /opt/airflow/project/dbt "
            "--profiles-dir /opt/airflow/config/dbt"
        ),
        cwd="/tmp",
    )

    quality_audit = BashOperator(
        task_id="run_quality_audit",
        bash_command=(
            "PYTHONPATH=/opt/airflow/project "
            "python scripts/quality/run_quality_audit.py"
        ),
        cwd=PROJECT_DIR,
    )

    quality_report = BashOperator(
        task_id="generate_quality_report",
        bash_command=(
            "PYTHONPATH=/opt/airflow/project "
            "python scripts/quality/generate_quality_report.py"
        ),
        cwd=PROJECT_DIR,
    )

    (
        download_data
        >> ingest_data
        >> dbt_run
        >> dbt_test
        >> quality_audit
        >> quality_report
    )
