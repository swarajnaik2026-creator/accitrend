import sqlite3
import pandas as pd

def connect():
    c = sqlite3.connect("data/reports.db")
    c.execute("""CREATE TABLE IF NOT EXISTS reports(id INTEGER PRIMARY KEY, station TEXT,
        condition TEXT, valid_from TEXT, valid_until TEXT, status TEXT DEFAULT 'Pending')""")
    return c

def add(station, condition, start, end):
    with connect() as c:
        c.execute("INSERT INTO reports(station,condition,valid_from,valid_until) VALUES(?,?,?,?)",
                  (station, condition, str(start), str(end)))

def verify(report_id):
    with connect() as c:
        c.execute("UPDATE reports SET status='Verified' WHERE id=?", (int(report_id),))

def all_reports():
    with connect() as c:
        return pd.read_sql("SELECT * FROM reports ORDER BY id DESC", c)
