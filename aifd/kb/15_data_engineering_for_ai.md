---
title: Data Engineering and Data Strategy for AI
tags: [data engineering, data pipelines, etl, data quality, data strategy, lakehouse, synthetic data, labeling]
audience: [fda, fde]
---

## Data readiness assessment
- Inventory sources (systems of record, documents, logs, tickets, emails, images), owners, formats, volumes, refresh rates.
- Quality: completeness, accuracy, consistency, timeliness, duplication; label availability.
- Access: APIs, permissions, PII/PHI, legal basis for use, residency, retention.
- "Garbage in, garbage out" applies even more to RAG and fine-tuning — budget time for cleaning.

## Architectures
- Lakehouse (Delta Lake, Apache Iceberg, Hudi) on object storage with engines such as Spark, Databricks, Snowflake, BigQuery, Trino, DuckDB.
- Ingestion/ELT: Fivetran, Airbyte, Kafka/Confluent, Debezium (CDC), cloud-native connectors.
- Transformation and orchestration: dbt, Airflow, Dagster, Prefect, Azure Data Factory, AWS Glue, Step Functions.
- Unstructured pipelines for AI: document parsing → chunking → embedding → index sync with incremental updates and deletes.
- Governance: catalogs and lineage (Unity Catalog, Purview, DataHub, OpenMetadata, Collibra), data contracts.

## Labelling and synthetic data
- Labelling tools: Label Studio, Labelbox, Scale AI, Snorkel (weak supervision), Argilla, Prodigy.
- LLM-assisted labelling with human verification for speed; measure agreement.
- Synthetic data for evals, rare cases and privacy; validate distribution and avoid training-on-test leakage.

## Text-to-SQL and analytics assistants
- Provide schema descriptions, business glossary, example queries and a semantic layer (dbt Semantic Layer, Cube, LookML) for accuracy.
- Enforce read-only roles, query cost limits and row-level security; validate SQL before execution; show the generated SQL to users.
