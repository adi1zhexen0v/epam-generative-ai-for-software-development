import json
import time
import xml.etree.ElementTree as ET
from pathlib import Path
import requests

API_URL = "https://gravityfalls.fandom.com/api.php"
HEADERS = {"User-Agent": "MysteryArchivesRAG/0.1 (student project)"}
DATA_DIR = Path(__file__).resolve().parent.parent / "data"

def download_page(title: str) -> bytes:
    response = requests.get(
        API_URL, 
        params={
            "action": "query", 
            "export": 1, 
            "exportnowrap": 1, 
            "titles": title
        },
        headers=HEADERS, 
        timeout=30
    )
    response.raise_for_status()

    if ET.fromstring(response.content).find("{*}page") is None:
        raise ValueError("Page not found")
    return response.content

def main() -> None:
    sources = json.loads((DATA_DIR / "sources.json").read_text(encoding="utf-8"))
    failed = []

    for number, source in enumerate(sources):
        label = f"[{number + 1}/{len(sources)}] {source['id']}"
        try:
            content = download_page(source["title"])
            path = DATA_DIR / "raw" / f"{source['type']}s" / f"{source['id']}.xml"
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content)
            print(f"{label} DOWNLOADED ({len(content) // 1024} KB)")
        except (requests.RequestException, ET.ParseError, ValueError) as error:
            print(f"{label} FAILED: {error}")
            failed.append(source["id"])
        time.sleep(1)

    print(f"Done: {len(sources) - len(failed)}/{len(sources)} saved. Failed: {failed}")

if __name__ == "__main__":
    main()
