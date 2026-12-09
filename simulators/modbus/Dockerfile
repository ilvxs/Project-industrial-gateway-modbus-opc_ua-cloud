FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1

WORKDIR /app

COPY simulators/modbus/requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY simulators/ ./simulators/

EXPOSE 5020

CMD ["python", "-m", "simulators.modbus.server"]
