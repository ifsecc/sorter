from datetime import datetime
from airflow import DAG
from airflow.providers.amazon.aws.sensors.s3 import S3KeySensor
from airflow.providers.amazon.aws.transfers.s3_to_gcs import S3ToGCSOperator
from airflow.providers.google.cloud.transfers.gcs_to_bigquery import GCSToBigQueryOperator
from airflow.operators.bash import BashOperator

S3_BUCKET = "your-s3-bucket"
S3_PREFIX = "raw/*.csv"
GCS_BUCKET = "your-gcs-bucket"
GCS_PREFIX = "landing/"
BQ_TABLE = "your-gcp-project.mini_dw.stg_sales"

with DAG(
    dag_id="s3_to_bq_mini_dw",
    start_date=datetime(2024,1,1),
    schedule_interval="@daily",
    catchup=False,
    tags=["mini-dw"],
) as dag:

    wait = S3KeySensor(
        task_id="wait_for_csv",
        bucket_name=S3_BUCKET,
        bucket_key=S3_PREFIX,
        wildcard_match=True,
        poke_interval=60,
        timeout=3600,
    )

    copy = S3ToGCSOperator(
        task_id="s3_to_gcs",
        source_bucket=S3_BUCKET,
        source_object=S3_PREFIX,
        destination_bucket=GCS_BUCKET,
        destination_object=GCS_PREFIX,
        move_object=False,
    )

    load = GCSToBigQueryOperator(
        task_id="gcs_to_bq",
        bucket=GCS_BUCKET,
        source_objects=[f"{GCS_PREFIX}*.csv"],
        destination_project_dataset_table=BQ_TABLE,
        skip_leading_rows=1,
        source_format="CSV",
        write_disposition="WRITE_APPEND",
        create_disposition="CREATE_IF_NEEDED",
        autodetect=True,
        time_partitioning={"type": "DAY", "field": "order_date"},
    )

    dbt_build = BashOperator(
        task_id="dbt_build",
        bash_command="cd /opt/airflow/dbt && dbt deps && dbt build --profiles-dir .",
    )

    wait >> copy >> load >> dbt_build
