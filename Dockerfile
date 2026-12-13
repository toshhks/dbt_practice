FROM apache/airflow:2.10.5

USER root
RUN apt-get update \
  && apt-get install -y --no-install-recommends \
    postgresql-client \
    default-mysql-client \
  && apt-get clean \
  && rm -rf /var/lib/apt/lists/*

USER airflow
RUN pip install --no-cache-dir \
  "apache-airflow-providers-airbyte>=5.0.0" \
  "apache-airflow-providers-postgres" \
  "apache-airflow-providers-mysql" \
  "PyYAML"
