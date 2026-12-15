FROM python:3.11-slim

WORKDIR /app
COPY mock_model.py .

USER 10001
EXPOSE 8000
CMD ["python", "mock_model.py"]
