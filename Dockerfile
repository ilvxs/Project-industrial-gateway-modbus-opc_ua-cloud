
FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY simulators/ ./simulators/

EXPOSE 5020

CMD ["python", "-m", "simulators.modbus.server"]
