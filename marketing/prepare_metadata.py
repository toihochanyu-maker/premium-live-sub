from pathlib import Path
import argparse
import json

DATA = {
    "vi": {
        "name": "Premium Live Sub: Dịch AI",
        "subtitle": "Dịch phụ đề trực tiếp",
        "keywords": "video,tiếng Trung,tiếng Nhật,tiếng Anh,ngoại ngữ",
        "description": "Theo dõi nội dung ngoại ngữ với phụ đề dịch trong cửa sổ nổi khi sử dụng nội dung tương thích."
    },
    "en-US": {
        "name": "Premium Live Sub: Translate",
        "subtitle": "Live translated captions",
        "keywords": "video,speech,language,learning,subtitles",
        "description": "Follow foreign-language content with translated captions in a floating window when using compatible content."
    }
}

# Keep Vietnamese storefront metadata in one source of truth.
vi = json.loads(Path(__file__).with_name("app-store-vi.json").read_text(encoding="utf-8"))
DATA["vi"] = {key: vi[key] for key in ("name", "subtitle", "keywords", "description", "promotional_text")}

def validate(data):
    for locale, fields in data.items():
        for field, limit in {"name":30,"subtitle":30,"keywords":100,"description":4000}.items():
            value = fields[field]
            length = len(value.encode("utf-8")) if field == "keywords" else len(value)
            if not value.strip() or length > limit:
                raise ValueError(f"{locale}/{field}: {length}/{limit}")
        if "promotional_text" in fields and not 0 < len(fields["promotional_text"]) <= 170:
            raise ValueError(f"{locale}/promotional_text exceeds limit or is empty")
        if len(fields["name"]) < 2:
            raise ValueError("Name too short")

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=Path("fastlane/metadata"))
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    validate(DATA)
    if not args.check:
        for locale, fields in DATA.items():
            folder = args.output / locale
            folder.mkdir(parents=True, exist_ok=True)
            for field, value in fields.items():
                path = folder / (field + ".txt")
                if path.exists() and path.read_text(encoding="utf-8").strip() != value:
                    raise FileExistsError(path)
                path.write_text(value + "\n", encoding="utf-8")
    print("Draft metadata validated; no upload performed.")

if __name__ == "__main__":
    main()
