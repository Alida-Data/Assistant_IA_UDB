FROM apache/airflow:2.9.3

USER root

RUN pip install --no-cache-dir \
    sentence-transformers \
    torch

USER airflow
