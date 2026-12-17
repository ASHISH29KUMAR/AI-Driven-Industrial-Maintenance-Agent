
"""
Sensor Stream Simulator
Processes CSV data as time-shifted events to simulate a real-time IoT stream.
"""

import csv
import time
import random
import os
from datetime import datetime, timedelta
from typing import Optional

import mysql.connector
from sqlmodel import Session, select

from database.connection import engine
from database.models import SensorLog, Machine


# Configuration
CSV_PATH = "data/real_sensors.csv"

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "user": os.getenv("DB_USER", "user"),
    "password": os.getenv("DB_PASSWORD", "industrial_secret_password"),
    "database": os.getenv("DB_NAME", "industrial_db"),
    "port": int(os.getenv("DB_PORT", "3306"))
}

# Simulation configuration
TIME_ACCELERATION = 1.0
BASE_TIME_OFFSET_DAYS = 30


def get_machine_ids() -> list:
    """Get all available machine IDs from the database."""
    try:
        with Session(engine) as session:
            statement = select(Machine.id)
            results = session.exec(statement).all()

            return list(results) if results else list(range(1, 11))

    except Exception as e:
        print(f"Warning: Could not fetch machine IDs: {e}")
        return list(range(1, 11))


def insert_sensor_log(
    machine_id: int,
    timestamp: datetime,
    air_temp: float,
    proc_temp: float,
    rpm: float,
    torque: float,
    tool_wear: float,
    target: int,
    failure_type: str
):
    """Insert one sensor log entry into the database."""

    conn = None
    cursor = None

    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()

        query = """
        INSERT INTO sensor_logs
        (
            machine_id,
            timestamp,
            air_temp_k,
            process_temp_k,
            rpm,
            torque_nm,
            tool_wear_min,
            target,
            failure_type
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        """

        cursor.execute(
            query,
            (
                machine_id,
                timestamp,
                air_temp,
                proc_temp,
                rpm,
                torque,
                tool_wear,
                target,
                failure_type
            )
        )

        conn.commit()
        return True

    except Exception as e:
        print(f"Error inserting log: {e}")
        return False

    finally:
        if cursor:
            cursor.close()

        if conn and conn.is_connected():
            conn.close()


def stream_csv_data(
    speed_multiplier: float = 1.0,
    start_from: Optional[int] = None
):
    """Read CSV data and stream sensor readings into MariaDB."""

    # Locate CSV file
    if os.path.exists(CSV_PATH):
        csv_file = CSV_PATH

    elif os.path.exists(f"../{CSV_PATH}"):
        csv_file = f"../{CSV_PATH}"

    else:
        print(f"Error: CSV file not found at {CSV_PATH}")
        return

    print("Starting Sensor Stream Simulation")
    print(f"Source: {csv_file}")
    print(f"Database host: {DB_CONFIG['host']}")
    print(f"Speed: {speed_multiplier}x")

    machine_ids = get_machine_ids()

    base_time = datetime.now() - timedelta(
        days=BASE_TIME_OFFSET_DAYS
    )

    try:
        with open(csv_file, "r", encoding="utf-8-sig") as f:

            reader = csv.reader(f)
            header = next(reader, None)

            # Skip rows if requested
            if start_from:
                for _ in range(start_from):
                    try:
                        next(reader)
                    except StopIteration:
                        break

            row_count = start_from or 0

            for row in reader:
                row_count += 1

                try:
                    # AI4I dataset column mapping
                    air_temp = float(row[3])
                    proc_temp = float(row[4])
                    rpm = int(row[5])
                    torque = float(row[6])
                    wear = int(row[7])
                    target = int(row[8])

                    # Determine failure type
                    failure_type = "Normal"

                    if target == 1:

                        if len(row) > 9 and int(row[9]) == 1:
                            failure_type = "Tool Wear Failure (TWF)"

                        elif len(row) > 10 and int(row[10]) == 1:
                            failure_type = "Heat Dissipation Failure (HDF)"

                        elif len(row) > 11 and int(row[11]) == 1:
                            failure_type = "Power Failure (PWF)"

                        elif len(row) > 12 and int(row[12]) == 1:
                            failure_type = "Overstrain Failure (OSF)"

                        elif len(row) > 13 and int(row[13]) == 1:
                            failure_type = "Random Failure (RNF)"

                        else:
                            failure_type = "Unknown Failure"

                    # Select machine
                    machine_id = random.choice(machine_ids)

                    # Shift timestamp
                    minutes_offset = row_count * 5

                    timestamp = base_time + timedelta(
                        minutes=minutes_offset
                    )

                    # Insert into database
                    success = insert_sensor_log(
                        machine_id,
                        timestamp,
                        air_temp,
                        proc_temp,
                        rpm,
                        torque,
                        wear,
                        target,
                        failure_type
                    )

                    if success:

                        if row_count % 10 == 0:

                            status_icon = (
                                "🔥" if failure_type != "Normal"
                                else "✓"
                            )

                            print(
                                f"{status_icon} Row {row_count}: "
                                f"M{machine_id} | "
                                f"Temp: {proc_temp:.1f}K | "
                                f"RPM: {rpm}"
                            )

                        # Fast playback
                        time.sleep(
                            (5 * 60) / (1000 * speed_multiplier)
                        )

                except Exception as e:
                    print(
                        f"Skipping row {row_count}: {e}"
                    )
                    continue

    except FileNotFoundError:
        print(f"Could not find CSV file: {csv_file}")

    except KeyboardInterrupt:
        print("Sensor stream stopped.")

    except Exception as e:
        print(f"Simulator error: {e}")


if __name__ == "__main__":
    stream_csv_data()
