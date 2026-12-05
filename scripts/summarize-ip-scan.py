"""Summarize ScanCode JSON without treating detection as legal clearance."""
import json
import sys
from collections import Counter
from pathlib import Path

for name in sys.argv[1:]:
    data = json.loads(Path(name).read_text(encoding="utf-8"))
    files = [f for f in data["files"] if f.get("type") == "file"]
    licenses = Counter(f.get("detected_license_expression") or "NO_DETECTION" for f in files)
    errors = [{"path": f["path"], "errors": f["scan_errors"]} for f in data["files"] if f.get("scan_errors")]
    print(json.dumps({"report": name, "file_count": len(files), "license_counts": dict(licenses), "scan_errors": errors, "header_errors": [h.get("errors") for h in data.get("headers", []) if h.get("errors")], "review_required": True}, ensure_ascii=False, indent=2))
