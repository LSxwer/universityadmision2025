
import csv
import json
import requests
from bs4 import BeautifulSoup
import os
import time
import re

BASE_DATA_DIR = "university_data"
os.makedirs(BASE_DATA_DIR, exist_ok=True)

session = requests.Session()
session.headers.update({
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
})


def sanitize_filename(text):
    if not text:
        return "Unknown"

    text = str(text)

    for char in ['/', '\\', '?', '%', '*', ':', '|', '"', '<', '>']:
        text = text.replace(char, "_")

    text = re.sub(r'\s+', ' ', text).strip()

    return text


def clean_method_name(text, table_index):
    if not text:
        return f"Method_{table_index}"

    text = sanitize_filename(text)

    text = re.sub(
        r"Điểm chuẩn theo phương thức",
        "",
        text,
        flags=re.IGNORECASE
    )

    text = re.sub(
        r"năm\s*20\d\d",
        "",
        text,
        flags=re.IGNORECASE
    )

    text = text.strip()

    suspicious_keywords = [
        "Tên ngành",
        "Tổ hợp",
        "Tra cứu",
        "Tuyensinh247",
        "Lưu ý",
        "Xem thêm"
    ]

    if (
        len(text) > 120
        or any(keyword in text for keyword in suspicious_keywords)
    ):
        return f"Method_{table_index}"

    return text or f"Method_{table_index}"


def get_unique_filepath(folder, filename):
    base = filename
    counter = 1

    path = os.path.join(folder, f"{base}.json")

    while os.path.exists(path):
        path = os.path.join(
            folder,
            f"{base}_{counter}.json"
        )
        counter += 1

    return path


def extract_method_name(table, table_index):
    heading = table.find_previous(
        ['h2', 'h3', 'h4']
    )

    if heading:
        return clean_method_name(
            heading.get_text(" ", strip=True),
            table_index
        )

    return f"Method_{table_index}"


def scrape_school(code, name, url):
    print(f"\n🔄 Processing: {code} - {name}")

    school_folder_name = sanitize_filename(
        f"{code}_{name}"
    )

    school_dir = os.path.join(
        BASE_DATA_DIR,
        school_folder_name
    )

    os.makedirs(school_dir, exist_ok=True)

    try:
        response = session.get(
            url,
            timeout=20
        )

        response.raise_for_status()

    except Exception as e:
        print(f"❌ Failed request: {e}")
        return

    try:
        soup = BeautifulSoup(
            response.text,
            "html.parser"
        )

        tables = soup.find_all("table")

        if not tables:
            print("❌ No tables found")
            return

        print(f"📋 Found {len(tables)} tables")

        saved_files = 0

        for table_index, table in enumerate(
            tables,
            start=1
        ):

            try:
                method_name = extract_method_name(
                    table,
                    table_index
                )

                extracted_data = []

                rows = table.find_all("tr")

                for row in rows:

                    cols = row.find_all("td")

                    if len(cols) < 3:
                        continue

                    try:
                        major = cols[0].get_text(
                            " ",
                            strip=True
                        )

                        combinations = cols[1].get_text(
                            " ",
                            strip=True
                        )

                        score_raw = cols[2].get_text(
                            " ",
                            strip=True
                        )

                        score_clean = (
                            score_raw
                            .replace(",", ".")
                            .strip()
                        )

                        if not any(
                            c.isdigit()
                            for c in score_clean
                        ):
                            continue

                        try:
                            score = float(score_clean)
                        except:
                            score = score_raw

                        extracted_data.append({
                            "major": major,
                            "combinations": combinations,
                            "score_raw": score_raw,
                            "score": score
                        })

                    except Exception:
                        continue

                if not extracted_data:
                    print(
                        f"⚠️ Table {table_index} "
                        f"({method_name}) empty"
                    )
                    continue

                filepath = get_unique_filepath(
                    school_dir,
                    method_name
                )

                with open(
                    filepath,
                    "w",
                    encoding="utf-8"
                ) as f:

                    json.dump(
                        extracted_data,
                        f,
                        ensure_ascii=False,
                        indent=4
                    )

                print(
                    f"✅ Saved "
                    f"{len(extracted_data)} rows -> "
                    f"{os.path.basename(filepath)}"
                )

                saved_files += 1

            except Exception as table_error:

                print(
                    f"⚠️ Failed table "
                    f"{table_index}: "
                    f"{table_error}"
                )

                continue

        print(
            f"🎉 Finished "
            f"{code} - {name} "
            f"({saved_files} files)"
        )

    except Exception as e:
        print(
            f"❌ Parse error for "
            f"{code}: {e}"
        )


def process_all_schools():
    csv_file = "school_list.csv"

    if not os.path.exists(csv_file):
        print(
            f"❌ Missing file: "
            f"{csv_file}"
        )
        return

    with open(
        csv_file,
        "r",
        encoding="utf-8-sig"
    ) as file:

        schools = list(
            csv.DictReader(file)
        )

    print(
        f"🏫 Found "
        f"{len(schools)} schools"
    )

    for index, row in enumerate(
        schools,
        start=1
    ):

        try:
            code = row["code"].strip()
            name = row["name"].split("-")[-1].strip()
            url = row["url"].strip()

            print(
                "\n" + "=" * 60
            )

            print(
                f"[{index}/{len(schools)}]"
            )

            scrape_school(
                code,
                name,
                url
            )

            time.sleep(1)

        except Exception as e:

            print(
                f"❌ Row {index} "
                f"failed: {e}"
            )

    print(
        "\n🎉 ALL SCHOOLS PROCESSED"
    )


if __name__ == "__main__":
    process_all_schools()
