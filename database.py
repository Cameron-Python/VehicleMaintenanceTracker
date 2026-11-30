import os
from pathlib import Path

import mysql.connector
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent / ".env")


def connect():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "3306")),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        database=os.getenv("DB_NAME", "VehicleMaintenanceTracker"),
    )


def query(sql, values=(), change=False):
    connection = connect()
    cursor = None
    try:
        cursor = connection.cursor(dictionary=True)
        cursor.execute(sql, values)
        if change:
            connection.commit()
            return cursor.lastrowid
        return cursor.fetchall()
    except Exception:
        connection.rollback()
        raise
    finally:
        if cursor is not None:
            cursor.close()
        connection.close()
