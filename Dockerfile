# Tier 1 of the artifact: rebuild the report's tables from the saved runs (no LLM, no GPU).
FROM python:3.11-slim
WORKDIR /artifact
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
CMD ["bash", "scripts/reproduce.sh"]
