import argparse
import subprocess
from pathlib import Path
import tempfile

p = argparse.ArgumentParser()
p.add_argument("recording", type=Path)
p.add_argument("output", type=Path)
p.add_argument("--language", choices=["Trung","Nhật","Hàn","Anh"], default="Trung")
a = p.parse_args()
if not a.recording.is_file():
    p.error("Real device recording required")
if a.recording.resolve() == a.output.resolve():
    p.error("Output must differ from input")
duration = float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","default=nw=1:nk=1",str(a.recording)], text=True))
if duration < 15:
    p.error("Provide at least 15 seconds of real footage")
a.output.parent.mkdir(parents=True, exist_ok=True)
with tempfile.TemporaryDirectory() as tmp:
    hook = Path(tmp)/"hook.txt"
    end = Path(tmp)/"end.txt"
    hook.write_text(f"Video tiếng {a.language} mới đăng?\nChưa có Vietsub?", encoding="utf-8")
    end.write_text("Premium Live Sub\nKhông chờ Vietsub, xem hiểu ngay!\nTheo dõi để trải nghiệm khi ra mắt", encoding="utf-8")
    base = "scale=1080:1320:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2:color=0x101827,setsar=1,fps=30"
    font = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    for path, start, stop, size, y in [(hook,0,4,48,130),(end,11,15,38,1580)]:
        base += f",drawtext=fontfile={font}:textfile={path}:expansion=none:fontcolor=white:fontsize={size}:x=(w-text_w)/2:y={y}:line_spacing=12:enable='between(t,{start},{stop})'"
    subprocess.run(["ffmpeg","-nostdin","-n","-i",str(a.recording),"-t","15","-vf",base,"-map","0:v:0","-map","0:a?","-c:v","libx264","-pix_fmt","yuv420p","-c:a","aac","-movflags","+faststart",str(a.output)],check=True)
