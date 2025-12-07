from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta
from services import monitoring_service

default_args = {
    'owner': 'mrv',
    'depends_on_past': False,
    'retries': 2,
    'retry_delay': timedelta(minutes=5),
}

with DAG('monthly_monitoring', default_args=default_args, schedule_interval='@monthly', start_date=datetime(2025,1,1), catchup=False) as dag:

    def run_monthly_monitoring(**context):
        monitoring_service.run_monthly_monitoring()

    t1 = PythonOperator(
        task_id='monthly_monitoring_run',
        python_callable=run_monthly_monitoring
    )

