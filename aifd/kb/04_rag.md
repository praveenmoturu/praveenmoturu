---
title: Retrieval-Augmented Generation (RAG)
tags: [rag, retrieval, embeddings, vector database, chunking, reranking, hybrid search, knowledge]
audience: [fda, fde]
---

## What RAG is and when to use it
- RAG retrieves relevant documents at query time and passes them to the LLM as context, so answers are grounded in up-to-date, private, citable knowledge.
- Use RAG when knowledge changes, is proprietary, must be cited, or is too large for the context window. Prefer it over fine-tuning for injecting facts; fine-tuning is better for behaviour, format and style.
- Long-context models reduce but do not remove the need for RAG (cost, latency, access control, freshness).

## Reference pipeline
1. **Ingest**: connectors (SharePoint, Confluence, Google Drive, S3, databases, ticketing), parsing (Unstructured, LlamaParse, Azure Document Intelligence, AWS Textract, Docling) incl. tables, images and OCR.
2. **Chunk**: split into retrievable units with metadata (source, title, section, date, ACLs).
3. **Embed**: compute vectors with an embedding model; store with metadata.
4. **Retrieve**: hybrid search (dense vectors + BM25 keyword) with metadata filters and access-control filtering.
5. **Rerank**: cross-encoder reranker (Cohere Rerank, BGE reranker, Voyage, Jina) to reorder the top 20–100 candidates to the best 3–10.
6. **Generate**: prompt with instructions + context + question; require citations; refuse when unsupported.
7. **Evaluate & monitor**: retrieval and answer quality, latency, cost, feedback.

## Chunking strategies
- Fixed-size with overlap (e.g. 300–800 tokens, 10–20% overlap) — simple baseline.
- Structure-aware: split on headings, paragraphs, Markdown/HTML structure, code functions, table rows.
- Semantic chunking: split where embedding similarity drops.
- Parent–child / small-to-big: retrieve small chunks, pass the larger parent section to the LLM.
- Contextual retrieval: prepend a short LLM-generated summary of the document to each chunk before embedding (reported large reductions in retrieval failures).
- Always keep metadata; tune chunk size with evals.

## Embeddings and vector databases
- Embedding models: OpenAI text-embedding-3, Cohere Embed v3/v4, Voyage, Google text-embedding/Gemini embeddings, open BGE/E5/GTE/Nomic/Jina. Check MTEB for your language/domain; consider dimensionality and cost.
- Vector stores: pgvector (Postgres — great default if you already run Postgres), Pinecone, Weaviate, Qdrant, Milvus/Zilliz, Chroma, LanceDB, Elasticsearch/OpenSearch (hybrid), Redis, MongoDB Atlas Vector Search, Azure AI Search, Vertex AI Vector Search, Amazon OpenSearch/Kendra/Bedrock Knowledge Bases.
- Index types: HNSW (fast, memory-heavy), IVF, PQ quantisation, DiskANN. Tune recall vs latency.
- Re-embed everything when you change embedding models; version your indexes.

## Advanced retrieval patterns
- **Query rewriting/expansion**, multi-query, HyDE (embed a hypothetical answer).
- **Hybrid search** with reciprocal rank fusion (RRF).
- **Metadata filtering and self-querying** (LLM extracts filters from the question).
- **GraphRAG / knowledge graphs** for multi-hop and global "summarise the corpus" questions (Microsoft GraphRAG, Neo4j).
- **Agentic RAG**: the agent decides when/what to retrieve, iterates, and uses multiple tools (search, SQL, APIs).
- **Text-to-SQL** for structured data instead of embedding tables.
- **Multimodal RAG**: retrieve images, diagrams, slides (ColPali-style visual retrieval).

## Evaluating RAG
- Retrieval: recall@k, precision@k, MRR, nDCG against labelled question→relevant-chunk pairs.
- Generation: faithfulness/groundedness (claims supported by context), answer relevance, correctness vs reference, citation accuracy.
- Tools: RAGAS, TruLens, DeepEval, Arize Phoenix, LangSmith, promptfoo.
- Build a golden set of 50–200 real user questions with expected answers and sources.

## Common failure modes and fixes
- Wrong chunks retrieved → hybrid search, reranking, better chunking, query rewriting, metadata.
- Right chunks but wrong answer → better prompt, stronger model, fewer/cleaner chunks, citations.
- Stale or duplicate content → incremental sync, dedup, document lifecycle.
- Security leaks → enforce document-level ACLs at retrieval time; never rely on the LLM to hide data.
- Tables/PDF layouts garbled → layout-aware parsing, convert tables to Markdown, multimodal parsing.
