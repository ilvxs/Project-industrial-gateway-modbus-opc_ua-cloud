FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1

WORKDIR /app

COPY simulators/opcua/requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY simulators/ ./simulators/

EXPOSE 4840

CMD ["python", "-m", "simulators.opcua.serveur"]
