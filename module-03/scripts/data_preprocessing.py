import json
import re
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path

import mwparserfromhell
from mwparserfromhell.nodes import ExternalLink, HTMLEntity, Tag, Template, Text, Wikilink

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

INFOBOXES = {"episode", "character", "creature", "object", "place"}
SKIP_FIELDS = {"name", "image", "featured", "#", "international"}
SKIP_SECTIONS = {"references", "credits", "video", "gallery", "see also", "sightings", "cryptogram", "cryptograms", "cut scenes", "end credits montage cut scenes",}

APPEAR_TEMPLATE = re.compile(r"\{\{\s*Appear\s*\|(.*?)\}\}", re.IGNORECASE)
APPEAR_CODE = re.compile(r"([12])(\d\d)([a-z]*)")
APPEAR_KINDS = {
    "": "appears",
    "nl": "appears",
    "u": "appears",
    "f": "flashback",
    "fnl": "flashback",
    "vo": "voice only",
    "m": "mentioned",
    "p": "pictured",
    "l": "likeness",
}

APPEARANCE_LABELS = {
    "appears": "appears in",
    "mentioned": "is mentioned in",
    "flashback": "appears in a flashback in",
    "pictured": "is pictured in",
    "voice only": "is heard (voice only) in",
    "likeness": "appears as a likeness in",
}
ENTITY_LABELS = {
    "character": "Characters",
    "creature": "Creatures",
    "artifact": "Artifacts",
    "location": "Locations",
}

def template_to_text(template: Template) -> str:
    name = template.name.strip().lower()
    if name not in {"w", "expand", "quote"}:
        return ""
    values = [to_text(param.value).strip() for param in template.params if not param.showkey]
    values = [value for value in values if value]
    if not values:
        return ""
    if name == "w":
        return values[-1]
    if name == "expand":
        return ", ".join(values)
    source = ", ".join(values[1:])
    return f'"{values[0]}" — {source}\n' if source else f'"{values[0]}"\n'

def to_text(wikicode) -> str:
    parts = []
    for node in wikicode.nodes:
        if isinstance(node, Text):
            parts.append(str(node))
        elif isinstance(node, HTMLEntity):
            parts.append(node.normalize())
        elif isinstance(node, Wikilink):
            title = str(node.title).strip()
            if not title.lower().startswith(("file:", "image:", "category:")):
                parts.append(to_text(node.text) if node.text else title)
        elif isinstance(node, ExternalLink):
            parts.append(to_text(node.title) if node.title else "")
        elif isinstance(node, Template):
            parts.append(template_to_text(node))
        elif isinstance(node, Tag):
            tag = str(node.tag).strip().lower()
            if tag == "br":
                parts.append(", ")
            elif tag == "li":
                parts.append("- ")
            elif tag in {"td", "th"}:
                parts.append(to_text(node.contents) + " ")
            elif tag not in {"ref", "gallery"} and node.contents:
                parts.append(to_text(node.contents))
    return "".join(parts)

def render(wikicode) -> str:
    text = to_text(mwparserfromhell.parse(str(wikicode)))
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"^ +| +$", "", text, flags=re.MULTILINE)
    text = re.sub(r"^(- ?)+", "- ", text, flags=re.MULTILINE)
    text = re.sub(r"^- ?$", "", text, flags=re.MULTILINE)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()

def extract_infobox(code) -> dict:
    for template in code.filter_templates(recursive=False):
        if template.name.strip().lower() in INFOBOXES:
            infobox = {}
            for param in template.params:
                key = str(param.name).strip()
                value = render(param.value).replace("\n", " ")
                if key not in SKIP_FIELDS and value:
                    infobox[key] = value
            return infobox
    return {}

def extract_sections(code) -> list[dict]:
    sections = []
    parent = ""
    for section in code.get_sections(flat=True, include_lead=True):
        headings = section.filter_headings(recursive=False)
        if headings:
            heading = headings[0]
            name = render(heading.title)
            if heading.level <= 2:
                parent = name
            title = f"{parent} / {name}" if heading.level > 2 and parent else name
            if parent.lower() in SKIP_SECTIONS or name.lower() in SKIP_SECTIONS:
                continue
        else:
            title = "Introduction"
        text = render(section)
        if text:
            sections.append({
                "title": title,
                "text": text,
            })
    return sections

def extract_links(code, title_to_id: dict, own_id: str) -> list[str]:
    ids = set()
    for link in code.filter_wikilinks():
        title = str(link.title).split("#")[0].strip().replace("_", " ")
        if title:
            title = title[0].upper() + title[1:]
        page_id = title_to_id.get(title)
        if page_id and page_id != own_id:
            ids.add(page_id)
    return sorted(ids)

def extract_appearances(wikitext: str, episode_ids: set) -> list[dict]:
    found = {}
    for match in APPEAR_TEMPLATE.finditer(wikitext):
        for code in match.group(1).split("|"):
            code = code.strip(" }")
            if code in {"all1", "all2"}:
                for number in range(1, 21):
                    found.setdefault(f"s0{code[-1]}e{number:02d}", "appears")
            parts = APPEAR_CODE.fullmatch(code)
            if parts and parts.group(3) in APPEAR_KINDS:
                episode_id = f"s0{parts.group(1)}e{parts.group(2)}"
                found.setdefault(episode_id, APPEAR_KINDS[parts.group(3)])
    return [
        {
            "episode_id": episode_id,
            "kind": kind,
        }
        for episode_id, kind in sorted(found.items())
        if episode_id in episode_ids
    ]

def episode_label(episode: dict) -> str:
    return f"{episode['title']} (S{episode['season']}E{episode['episode']:02d})"

def build_appearances_text(document: dict, documents_by_id: dict) -> str:
    lines = []
    for kind, label in APPEARANCE_LABELS.items():
        episodes = [
            episode_label(documents_by_id[appearance["episode_id"]])
            for appearance in document["appearances"]
            if appearance["kind"] == kind
        ]
        if episodes:
            lines.append(f"{document['title']} {label}: {', '.join(episodes)}.")
    return "\n".join(lines)

def build_entities_text(document: dict, documents_by_id: dict) -> str:
    lines = []
    for entity_type, label in ENTITY_LABELS.items():
        names = [
            documents_by_id[entity_id]["title"]
            for entity_id in document["entities"]
            if documents_by_id[entity_id]["type"] == entity_type
        ]
        if names:
            lines.append(f"{label} in {episode_label(document)}: {', '.join(names)}.")
    return "\n".join(lines)

def read_page(path: Path) -> tuple[str, int, str]:
    revision = ET.parse(path).getroot().find("{*}page/{*}revision")
    wikitext = revision.findtext("{*}text") or ""
    return wikitext, int(revision.findtext("{*}id")), revision.findtext("{*}timestamp")

def main() -> None:
    sources = json.loads((DATA_DIR / "sources.json").read_text(encoding="utf-8"))
    title_to_id = {source["title"]: source["id"] for source in sources}
    episode_ids = {source["id"] for source in sources if source["type"] == "episode"}
    documents = []
    warning_count = 0

    for number, source in enumerate(sources, start=1):
        page_type, page_id = source["type"], source["id"]
        wikitext, revision_id, timestamp = read_page(DATA_DIR / "raw" / f"{page_type}s" / f"{page_id}.xml")
        wikitext = wikitext.replace("{{PAGENAME}}", source["title"])
        code = mwparserfromhell.parse(wikitext)
        infobox = extract_infobox(code)
        warnings = [] if infobox else ["no infobox"]

        document = {
            "id": page_id,
            "type": page_type,
            "title": source["title"],
            "url": source["url"],
            "revision_id": revision_id,
            "revision_timestamp": timestamp,
        }
        if page_type == "episode":
            document["season"] = int(page_id[1:3])
            document["episode"] = int(page_id[4:6])
            document["entities"] = []
        else:
            document["appearances"] = extract_appearances(wikitext, episode_ids)
            if not document["appearances"]:
                warnings.append("no appearances")
        document["infobox"] = infobox
        document["links"] = extract_links(code, title_to_id, page_id)

        sections = extract_sections(code)
        if infobox:
            profile = "\n".join(f"{key.capitalize()}: {value}" for key, value in infobox.items())
            sections.insert(0, {
                "title": "Profile",
                "text": profile,
            })
        document["sections"] = sections
        documents.append(document)

        warning_count += len(warnings)
        warning_text = "".join(f" WARNING: {warning}" for warning in warnings)
        print(f"[{number}/{len(sources)}] {page_id} PROCESSED{warning_text}")

    appearing = defaultdict(set)
    for document in documents:
        for appearance in document.get("appearances", []):
            appearing[appearance["episode_id"]].add(document["id"])
    for document in documents:
        if document["type"] == "episode":
            linked = {page_id for page_id in document["links"] if page_id not in episode_ids}
            document["entities"] = sorted(linked | appearing[document["id"]])

    documents_by_id = {document["id"]: document for document in documents}
    for document in documents:
        if document["type"] == "episode":
            title = "Characters and entities"
            text = build_entities_text(document, documents_by_id)
        else:
            title = "Appearances"
            text = build_appearances_text(document, documents_by_id)
        if text:
            document["sections"].append({
                "title": title,
                "text": text,
            })

    for document in documents:
        path = DATA_DIR / "processed" / f"{document['type']}s" / f"{document['id']}.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(document, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    section_count = sum(len(document["sections"]) for document in documents)
    print(f"Done: {len(documents)} documents, {section_count} sections, {warning_count} warnings.")

if __name__ == "__main__":
    main()
