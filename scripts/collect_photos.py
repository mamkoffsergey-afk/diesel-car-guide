import json
import urllib.request
import urllib.parse
from pathlib import Path

MODELS = [
    "Skoda Fabia I Combi", "Skoda Fabia II Combi",
    "Skoda Octavia I Combi", "Skoda Octavia II Combi",
    "Volvo V40 first generation", "Toyota Corolla E110 wagon",
    "Toyota Corolla E120 wagon", "Toyota Avensis T22 wagon",
    "Toyota Avensis T25 wagon", "Toyota Corolla Verso",
    "Toyota Avensis Verso", "Toyota Verso"
]
headers = {"User-Agent": "DieselCarGuide/1.0 (https://github.com/mamkoffsergey-afk/diesel-car-guide)"}
out = Path("photo-candidates")
out.mkdir(exist_ok=True)
manifest = {}
for model in MODELS:
    params = dict(action="query", generator="search", gsrsearch=model+" filetype:bitmap", gsrnamespace=6, gsrlimit=5, prop="imageinfo", iiprop="url|extmetadata|mime", iiurlwidth=800, format="json")
    req = urllib.request.Request("https://commons.wikimedia.org/w/api.php?"+urllib.parse.urlencode(params), headers=headers)
    with urllib.request.urlopen(req, timeout=60) as response:
        pages = json.load(response).get("query", {}).get("pages", {})
    candidates = []
    for page in pages.values():
        info = page.get("imageinfo", [{}])[0]
        meta = info.get("extmetadata", {})
        license = meta.get("LicenseShortName", {}).get("value", "")
        if not (license.startswith(("CC BY", "CC0")) or license == "Public domain"):
            continue
        candidates.append(dict(title=page["title"], source=info.get("descriptionurl"), image=info.get("url"), preview=info.get("thumburl"), license=license, license_url=meta.get("LicenseUrl", {}).get("value"), author=meta.get("Artist", {}).get("value"), review="pending"))
    manifest[model] = candidates
    print(model, len(candidates))
(out / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
