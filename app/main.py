import os
import psycopg2
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="Incident Triage API")

DB_HOST = os.getenv("DB_HOST")
DB_NAME = os.getenv("DB_NAME", "incidents_db")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASS = os.getenv("DB_PASS", "postgres")

class Incident(BaseModel):
    title: str
    severity: str = "medium"

def get_db_conn():
    return psycopg2.connect(
        host=DB_HOST, dbname=DB_NAME, user=DB_USER, password=DB_PASS, connect_timeout=3
    )

@app.get("/healthz")
def liveness():
    return {"status": "alive"}

@app.get("/readyz")
def readiness():
    if not DB_HOST:
        return {"status": "ready", "db": "not_configured"}
    try:
        conn = get_db_conn()
        conn.close()
        return {"status": "ready", "db": "connected"}
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"DB unavailable: {str(e)}")

@app.get("/incidents")
def list_incidents():
    if not DB_HOST:
        return {"incidents": [], "note": "DB not connected yet"}
    conn = get_db_conn()
    cur = conn.cursor()
    cur.execute("CREATE TABLE IF NOT EXISTS incidents (id SERIAL PRIMARY KEY, title TEXT, severity TEXT);")
    cur.execute("SELECT id, title, severity FROM incidents ORDER BY id DESC;")
    rows = [{"id": r[0], "title": r[1], "severity": r[2]} for r in cur.fetchall()]
    cur.close()
    conn.close()
    return {"incidents": rows}

@app.post("/incidents")
def create_incident(item: Incident):
    if not DB_HOST:
        raise HTTPException(status_code=503, detail="Database not configured")
    conn = get_db_conn()
    cur = conn.cursor()
    cur.execute("CREATE TABLE IF NOT EXISTS incidents (id SERIAL PRIMARY KEY, title TEXT, severity TEXT);")
    cur.execute("INSERT INTO incidents (title, severity) VALUES (%s, %s) RETURNING id;", (item.title, item.severity))
    new_id = cur.fetchone()[0]
    conn.commit()
    cur.close()
    conn.close()
    return {"id": new_id, "title": item.title, "severity": item.severity}

