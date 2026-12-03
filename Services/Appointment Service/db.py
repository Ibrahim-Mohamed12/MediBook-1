import mysql.connector
from flask import g
from config import DB_CONFIG


def get_db():
    """One connection per request, kept on g."""
    if "db" not in g:
        g.db = mysql.connector.connect(**DB_CONFIG)
    return g.db


def close_db(exc=None):
    """Flask calls this at the end of every request."""
    db = g.pop("db", None)
    if db is not None:
        try:
            db.close()
        except mysql.connector.Error:
            pass


def query_all(sql, params=()):
    """SELECT returning many rows -> list of dicts."""
    cur = get_db().cursor(dictionary=True)
    try:
        cur.execute(sql, params)
        return cur.fetchall()
    finally:
        cur.close()


def query_one(sql, params=()):
    """SELECT returning one row, or None."""
    cur = get_db().cursor(dictionary=True)
    try:
        cur.execute(sql, params)
        return cur.fetchone()
    finally:
        cur.close()


def execute(sql, params=()):
    """INSERT / UPDATE / DELETE. Returns the number of changed rows."""
    db = get_db()
    cur = db.cursor()
    try:
        cur.execute(sql, params)
        db.commit()
        return cur.rowcount
    finally:
        cur.close()
