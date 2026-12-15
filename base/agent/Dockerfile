FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY agent.py .

EXPOSE 8000

ENV MODEL_BASE_URL=http://model-server:8000/v1/chat/completions
ENV MODEL_NAME=qwen2.5-7b-instruct

CMD ["python", "-c", "import agent; import asyncio; print('agent ready')"]
