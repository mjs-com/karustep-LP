#!/usr/bin/env python3
"""Apply a staged rewrite payload (articles/rewrite-pending/<slug>.json):
replace the body, update ledger metadata, rebuild. For merge payloads
(with merge_from), also stub the merged-away page as a redirect, drop its
ledger entry/body, and remove its sitemap URL. File changes only;
the caller commits and pushes."""
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NS = "{http://www.sitemaps.org/schemas/sitemap/0.9}"
ET.register_namespace("", "http://www.sitemaps.org/schemas/sitemap/0.9")

STUB = """<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="utf-8">
<title>移動しました｜カルステップ</title>
<link rel="canonical" href="https://mjs.main.jp/karustep-LP/articles/{target}.html">
<meta http-equiv="refresh" content="0; url=/karustep-LP/articles/{target}.html">
<meta name="robots" content="noindex">
</head>
<body>
<p>この記事は <a href="/karustep-LP/articles/{target}.html">新しい記事</a> に統合されました。自動で移動しない場合はリンクをクリックしてください。</p>
</body>
</html>
"""


def main():
    slug = sys.argv[1]
    payload_path = ROOT / "articles" / "rewrite-pending" / f"{slug}.json"
    payload = json.loads(payload_path.read_text(encoding="utf-8"))

    ledger_path = ROOT / "articles" / "ledger.json"
    ledger = json.loads(ledger_path.read_text(encoding="utf-8"))
    entry = next((e for e in ledger if e["slug"] == slug), None)
    if entry is None:
        raise SystemExit(f"ledger entry not found: {slug}")

    (ROOT / "articles" / "bodies" / f"{slug}.html").write_text(payload["body_html"], encoding="utf-8")
    for key in ("title", "description", "main_keyword", "cluster"):
        entry[key] = payload[key]
    entry["status"] = "published"

    merged = payload.get("merge_from")
    if merged:
        ledger = [e for e in ledger if e["slug"] != merged]
        body = ROOT / "articles" / "bodies" / f"{merged}.html"
        if body.exists():
            body.unlink()
        (ROOT / "articles" / f"{merged}.html").write_text(STUB.format(target=slug), encoding="utf-8")
        sitemap = ROOT / "sitemap.xml"
        tree = ET.parse(sitemap)
        root = tree.getroot()
        for url in list(root):
            loc = url.find(f"{NS}loc")
            if loc is not None and f"/articles/{merged}.html" in (loc.text or ""):
                root.remove(url)
        tree.write(sitemap, encoding="utf-8", xml_declaration=True)
        print(f"merged {merged} -> {slug}: stub written, ledger entry and sitemap URL removed")

    ledger_path.write_text(json.dumps(ledger, ensure_ascii=False, indent=1), encoding="utf-8")

    sys.path.insert(0, str(ROOT / "tools"))
    import build_articles
    build_articles.build()
    payload_path.unlink()
    print(f"rewrite applied: {slug} (title: {entry['title']})")


if __name__ == "__main__":
    main()
