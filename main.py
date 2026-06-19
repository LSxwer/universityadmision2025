from fastapi import FastAPI
from fastapi.responses import FileResponse
import sqlite3
import requests

DB_NAME = "universities.db"

app = FastAPI()


def get_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


@app.get("/")
def get_homepage():
    return FileResponse("index.html")



@app.get("/api/search")
def search_universities(q: str = ""):

    response = requests.post(
        "http://127.0.0.1:7700/indexes/universities/search",
        json={
            "q": q,
            "limit": 20
        }
    )

    hits = response.json().get("hits", [])

    return {
        "results": hits
    }


@app.get("/api/university/{university_id}")
def get_university_details(university_id: int):

    conn = get_db()
    cur = conn.cursor()

    cur.execute("""
        SELECT
            id,
            method_name
        FROM methods
        WHERE university_id = ?
        ORDER BY method_name
    """, (university_id,))

    methods = []

    for method in cur.fetchall():

        method_id = method["id"]

        cur.execute("""
            SELECT
                major_name,
                combinations,
                score
            FROM majors
            WHERE method_id = ?
            ORDER BY major_name
        """, (method_id,))

        majors = []

        for major in cur.fetchall():
            majors.append({
                "major": major["major_name"],
                "combinations": major["combinations"],
                "score": major["score"]
            })

        methods.append({
            "method": method["method_name"],
            "majors": majors
        })

    conn.close()

    return {
        "methods": methods
    }