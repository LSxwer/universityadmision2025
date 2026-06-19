import sqlite3
import requests

conn = sqlite3.connect("universities.db")
conn.row_factory = sqlite3.Row

cur = conn.cursor()

cur.execute("""
    SELECT
        id,
        code,
        name
    FROM universities
""")

documents = []

for row in cur.fetchall():
    documents.append({
        "id": row["id"],
        "school_code": row["code"],
        "school_name": row["name"]
    })

response = requests.post(
    "http://127.0.0.1:7700/indexes/universities/documents",
    json=documents
)

print(response.text)