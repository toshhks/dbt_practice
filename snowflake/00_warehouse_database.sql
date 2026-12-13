-- Run once in Snowsight as ACCOUNTADMIN.
-- Creates warehouse, database, and schemas for the SADA project.

USE ROLE ACCOUNTADMIN;

CREATE WAREHOUSE IF NOT EXISTS SADA_WH
  WITH
    WAREHOUSE_SIZE = 'XSMALL'
    AUTO_SUSPEND = 60
    AUTO_RESUME = TRUE
    INITIALLY_SUSPENDED = TRUE
    COMMENT = 'SADA practice warehouse';

CREATE DATABASE IF NOT EXISTS SADA
  COMMENT = 'SADA: Snowflake Airflow dbt Airbyte';

USE DATABASE SADA;

CREATE SCHEMA IF NOT EXISTS PAGILA_RAW
  COMMENT = 'Raw Pagila tables loaded by Airbyte';

CREATE SCHEMA IF NOT EXISTS SAKILA_RAW
  COMMENT = 'Raw Sakila tables loaded by Airbyte';

CREATE SCHEMA IF NOT EXISTS STAGING
  COMMENT = 'dbt staging models';

CREATE SCHEMA IF NOT EXISTS INTERMEDIATE
  COMMENT = 'dbt intermediate models';

CREATE SCHEMA IF NOT EXISTS MARTS
  COMMENT = 'dbt mart models';

CREATE SCHEMA IF NOT EXISTS ANALYTICS
  COMMENT = 'dbt analytics models';