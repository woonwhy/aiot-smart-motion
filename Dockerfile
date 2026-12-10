FROM python:3.11-slim

WORKDIR /app

COPY ai/requirements.txt /tmp/requirements.txt

RUN pip install --no-cache-dir -r /tmp/requirements.txt

COPY . /app

WORKDIR /app/ai

CMD ["bash"]