import argparse, json
from pathlib import Path
p=argparse.ArgumentParser()
p.add_argument("catalog",type=Path)
p.add_argument("--locale",action="append",required=True)
a=p.parse_args()
data=json.loads(a.catalog.read_text(encoding="utf-8"))
assert data["sourceLanguage"]=="en"
assert data["strings"], "Empty catalog"
errors=[]
for key, entry in data["strings"].items():
    for locale in a.locale:
        unit=entry.get("localizations",{}).get(locale,{}).get("stringUnit",{})
        if unit.get("state")!="translated" or not unit.get("value","").strip():
            errors.append(f"{locale}: {key}")
if errors:
    raise SystemExit("Missing translations:\n"+"\n".join(errors))
print(f"Validated {len(data['strings'])} keys for {', '.join(a.locale)}")
