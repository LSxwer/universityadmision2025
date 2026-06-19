import os
import json
import sqlite3

DB_NAME = "universities.db" 
DATA_DIR = "university_data"

conn = sqlite3.connect(DB_NAME)
cursor = conn.cursor()

# Create tables

cursor.execute("""
CREATE TABLE IF NOT EXISTS universities (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    code TEXT,
    name TEXT
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS methods (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    university_id INTEGER,
    method_name TEXT
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS majors (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    method_id INTEGER,
    major_name TEXT,
    combinations TEXT,
    score REAL,
    score_raw TEXT
)
""")

conn.commit()

# Read all universities

for school_folder in os.listdir(DATA_DIR):

    school_path = os.path.join(
        DATA_DIR,
        school_folder
    )

    if not os.path.isdir(school_path):
        continue

    try:
        code, name = school_folder.split("_", 1)
    except:
        print(f"Skipping: {school_folder}")
        continue

    cursor.execute(
        """
        INSERT INTO universities
        (code, name)
        VALUES (?, ?)
        """,
        (code, name)
    )

    university_id = cursor.lastrowid

    print(f"Processing {name}")

    for json_file in os.listdir(school_path):

        if not json_file.endswith(".json"):
            continue

        method_name = json_file.replace(
            ".json",
            ""
        )

        cursor.execute(
            """
            INSERT INTO methods
            (
                university_id,
                method_name
            )
            VALUES (?, ?)
            """,
            (
                university_id,
                method_name
            )
        )

        method_id = cursor.lastrowid

        filepath = os.path.join(
            school_path,
            json_file
        )

        try:

            with open(
                filepath,
                "r",
                encoding="utf-8"
            ) as f:

                majors = json.load(f)

            for major in majors:

                cursor.execute(
                    """
                    INSERT INTO majors
                    (
                        method_id,
                        major_name,
                        combinations,
                        score,
                        score_raw
                    )
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (
                        method_id,
                        major.get(
                            "major",
                            ""
                        ),
                        major.get(
                            "combinations",
                            ""
                        ),
                        major.get(
                            "score"
                        ),
                        major.get(
                            "score_raw",
                            ""
                        )
                    )
                )

        except Exception as e:

            print(
                f"Failed {filepath}: {e}"
            )

conn.commit()
conn.close()

print("Done!")