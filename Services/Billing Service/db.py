import mysql.connector

from config import DB_CONFIG


def query_all(sql, params=()):
    with mysql.connector.connect(**DB_CONFIG) as connection:
        with connection.cursor(dictionary=True) as cursor:
            cursor.execute(sql, params)
            return cursor.fetchall()
