import argparse
import subprocess
import sys
from pathlib import Path

p=argparse.ArgumentParser(description="Render ads from language-specific real recordings")
p.add_argument("recordings",type=Path)
p.add_argument("output",type=Path)
a=p.parse_args()
languages={"zh":"Trung","ja":"Nhật","ko":"Hàn","en":"Anh"}
sources=[(key,lang,a.recordings/(key+".mp4")) for key,lang in languages.items() if (a.recordings/(key+".mp4")).is_file()]
if not sources:
    p.error("Supply at least one verified recording: zh.mp4, ja.mp4, ko.mp4, en.mp4")
for key,lang,source in sources:
    subprocess.run([sys.executable,str(Path(__file__).with_name("render-ad.py")),str(source),str(a.output/(key+"-ad.mp4")),"--language",lang],check=True)
print("Rendered:", ", ".join(key for key,_,_ in sources))
