from pathlib import Path
import struct, shutil, json
src=Path("../../branding/PremiumLiveSub-AppIcon.png")
assert src.is_file(), "Approved logo PNG missing"
data=src.read_bytes()
assert data[:8]==b"\x89PNG\r\n\x1a\n"
assert struct.unpack(">II",data[16:24])==(1024,1024)
assert data[25]==2, "Expected opaque RGB PNG"
icons=list(Path("LiveSub").rglob("AppIcon.appiconset"))
assert len(icons)==1, icons
dest=icons[0]
shutil.copyfile(src,dest/"AppIcon.png")
(dest/"Contents.json").write_text(json.dumps({"images":[{"filename":"AppIcon.png","idiom":"universal","platform":"ios","size":"1024x1024"}],"info":{"author":"xcode","version":1}},indent=2))
