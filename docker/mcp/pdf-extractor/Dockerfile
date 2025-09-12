FROM python:3.11-slim
WORKDIR /srv
COPY docker/mcp/pdf-extractor/requirements.txt /srv/requirements.txt
RUN pip install --no-cache-dir -r /srv/requirements.txt
COPY docker/mcp/pdf-extractor/server.py /srv/server.py
ENV HOST=0.0.0.0 PORT=8081
CMD ["uvicorn", "server:app", "--host", "0.0.0.0", "--port", "8081"]
