# 1. Operating System
FROM python:3.14-slim

# 2. Workdir
WORKDIR /app

# 3. Requirements
COPY requirements.txt .

# 4. Install
RUN pip install --no-cache-dir -r requirements.txt

# 5. Copy code
COPY . .

# 6. Command to run
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]