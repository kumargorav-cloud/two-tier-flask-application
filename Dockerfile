FROM python:3.12-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy source
COPY . .

# Create instance directory for SQLite DB
RUN mkdir -p instance

EXPOSE 5000

ENV FLASK_ENV=production

CMD ["python", "run.py"]
