import mysql.connector

from config import DB_CONFIG


def connect():
    return mysql.connector.connect(**DB_CONFIG)


def query_all(sql, params=()):
    with connect() as connection:
        with connection.cursor(dictionary=True) as cursor:
            cursor.execute(sql, params)
            return cursor.fetchall()
