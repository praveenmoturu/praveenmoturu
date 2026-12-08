---
title: Cloud and Enterprise AI Platforms
tags: [cloud, aws, azure, gcp, bedrock, sagemaker, vertex ai, azure openai, databricks, snowflake, platform]
audience: [fda, fde]
---

## AWS
- **Amazon Bedrock**: managed access to Anthropic Claude, Meta Llama, Mistral, Cohere, Amazon Nova, and others; Knowledge Bases (managed RAG), Agents/AgentCore, Guardrails, model evaluation, fine-tuning, provisioned throughput, cross-region inference.
- **SageMaker AI**: training, hosting, pipelines, JumpStart model hub, HyperPod for large-scale training. Amazon Q (business and developer assistants), Kendra (enterprise search), OpenSearch (vector + hybrid), Textract, Transcribe, Comprehend, Rekognition.
- Security: IAM, VPC endpoints/PrivateLink, KMS, CloudTrail.

## Microsoft Azure
- **Azure AI Foundry**: Azure OpenAI (OpenAI models with enterprise controls), model catalog (Llama, Mistral, Phi, DeepSeek, etc.), Agent Service, prompt flow, evaluations, content safety.
- Azure AI Search (vector + hybrid + semantic ranker — popular RAG backbone), Document Intelligence, Speech, Azure ML, Microsoft Fabric, Copilot Studio and Microsoft 365 Copilot extensibility.
- Security: Entra ID, Private Endpoints, managed identities, Key Vault, Purview for data governance.

## Google Cloud
- **Vertex AI**: Gemini models, Model Garden (Claude, Llama, Mistral, open models), Agent Builder/Agent Engine, Vertex AI Search, RAG Engine, Vector Search, evaluation, tuning, pipelines.
- BigQuery ML and Gemini in BigQuery, Document AI, Speech, TPUs, GKE. Security: VPC Service Controls, CMEK, IAM.

## Data platforms
- **Databricks**: Mosaic AI (model serving, vector search, agent framework, evaluation), Unity Catalog governance, MLflow, Spark.
- **Snowflake**: Cortex AI (LLM functions, Cortex Search, Cortex Analyst text-to-SQL), Snowpark ML.
- Others: Palantir AIP, IBM watsonx, Oracle OCI Generative AI, Salesforce Einstein/Agentforce, ServiceNow Now Assist, SAP Joule.

## Choosing a platform
- Follow the customer's primary cloud and data gravity — moving data is slow, costly and risky.
- Check model availability per region, quotas, data residency, compliance attestations, private networking, and pricing for provisioned vs on-demand.
- Avoid deep lock-in where the market moves fast: abstract model calls, keep prompts/evals portable, use open formats (Parquet, Iceberg, Delta) and open protocols (MCP, OpenTelemetry).
