FROM python:3.11-slim
WORKDIR /app
COPY pyproject.toml README.md ./
COPY aifd ./aifd
COPY knowledge ./knowledge
RUN pip install --no-cache-dir .
ENV AIFD_KNOWLEDGE_DIR=/app/knowledge
EXPOSE 8000
CMD ["uvicorn", "aifd.server:app", "--host", "0.0.0.0", "--port", "8000"]
