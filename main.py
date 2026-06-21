#!/usr/bin/env python3

import argparse
import json
import psycopg2

def readConfig():
    parser = argparse.ArgumentParser(description="Reading JSON-config from file")
    parser.add_argument(
        "--config",
        type=str,
        required=True,
        help="Path to the config"
    )

    args = parser.parse_args()

    with open(args.config, "r", encoding="utf-8") as f:
        return json.load(f)
    
def table_exists(table_name, cursor): 
  cursor.execute(f"SELECT COUNT(*) FROM information_schema.tables WHERE table_name = '{table_name}';")
  result = cursor.fetchone()[0]  
  return result > 0


def dtb_exists(dtb_name, cursor):
    cursor.execute(
        "SELECT 1 FROM pg_database WHERE datname = %s;",
        (dtb_name,)
    )
    exists = cursor.fetchone() is not None
    return exists

def main():
    config = readConfig()
    conn = psycopg2.connect(
        dbname=config['postgres']['dtbName'],
        user=config['postgres']['user'],
        password=config['postgres']['password'],
        host=config['postgres']['address']['ip'],
        port=config['postgres']['address']['port'],
    )

    cursor = conn.cursor()

    if not dtb_exists('sh', cursor):
       cursor.execute('CREATE DATABASE sh')
       print('dtb sh created')
    else:
       print('dtb sh already exists')

    if not table_exists('Devices', cursor):
        cursor.execute("""
            CREATE TABLE Devices (
            id SERIAL PRIMARY KEY,
            deviceId INT UNIQUE
               )
        """)
        print('table Devices created')
    else:
       print('table Devices already exists')

    if not table_exists('TemperatureSensors', cursor):
        cursor.execute("""
            CREATE TABLE TemperatureSensors (
            deviceId INT,
            sensorId INT PRIMARY KEY UNIQE,
            CONSTRAINT fk_deviceId FOREIGN KEY (deviceId) REFERENCES Devices(deviceId)
               )
        """)
        print('table TemperatureSensors created')
    else:
       print('table TemperatureSensors already exists')

    if not table_exists('Temperature', cursor):
        cursor.execute("""
            CREATE TABLE Temperature (
            sensorId INT,
            temperature FLOAT8,
            timeStamp BIGINT,
            CONSTRAINT fk_sensorId FOREIGN KEY (sensorId) REFERENCES TemperatureSensors(sensorId)
               )
        """)
        print('table Temperature created')
    else:
       print('table Temperature already exists')

if __name__ == "__main__":
    main()
