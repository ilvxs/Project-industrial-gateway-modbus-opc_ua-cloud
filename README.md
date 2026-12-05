@'
# Passerelle industrielle Modbus / OPC UA vers le Cloud

## Présentation

Ce projet consiste à développer une passerelle industrielle permettant
de collecter les données de machines utilisant Modbus TCP et OPC UA,
puis de les transmettre vers une infrastructure Cloud/IoT.

## Objectifs

- Simuler des équipements industriels utilisant Modbus TCP et OPC UA.
- Collecter et normaliser les données avec Node-RED.
- Transmettre les données via MQTT selon une architecture UNS.
- Calculer le TRS (Taux de Rendement Synthétique) en temps réel.
- Stocker les données industrielles dans InfluxDB.
- Visualiser les données et les indicateurs dans Grafana.

## Technologies prévues

- Python
- PyModbus
- AsyncUA
- Node-RED
- MQTT / Mosquitto
- InfluxDB
- Grafana
- Docker Compose
'@ | Set-Content -Encoding utf8 README.md