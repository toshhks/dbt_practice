FROM apache/airflow:2.10.5

USER root
RUN apt-get update \
  && apt-get install -y --no-install-recommends \
    postgresql-client \
    default-mysql-client \
  && apt-get clean \
  && rm -rf /var/lib/apt/lists/*

USER airflow
# Pin provider installs to Airflow 2.10.5 constraints (avoid upgrading core to 3.x).
ARG AIRFLOW_VERSION=2.10.5
ARG PYTHON_VERSION=3.12
ENV CONSTRAINT_URL="https://raw.githubusercontent.com/apache/airflow/constraints-${AIRFLOW_VERSION}/constraints-${PYTHON_VERSION}.txt"
RUN pip install --no-cache-dir \
  "apache-airflow-providers-airbyte>=3.0.0,<6.0.0" \
  "apache-airflow-providers-snowflake" \
  "apache-airflow-providers-postgres" \
  "apache-airflow-providers-mysql" \
  "PyYAML" \
  --constraint "${CONSTRAINT_URL}"
