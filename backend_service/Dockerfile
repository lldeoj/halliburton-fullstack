FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt /app/
RUN pip install --no-cache-dir -r requirements.txt
COPY . /app
EXPOSE 8000
CMD ["sh", "-c", "python app/database/wait_for_db.py && uvicorn main:app --host 0.0.0.0 --port 8000"]
