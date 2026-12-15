FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY agent.py .

USER 10001
EXPOSE 8000
ENTRYPOINT ["python", "agent.py"]
CMD ["serve"]
