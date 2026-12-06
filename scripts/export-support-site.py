from pathlib import Path
import argparse
import shutil

ROOT = Path(__file__).resolve().parents[1]
FILES = ('index.html', 'privacy.html')

if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('output', type=Path)
    args = p.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    for name in FILES:
        src = ROOT / 'marketing' / 'support-site' / name
        shutil.copyfile(src, args.output / name)
    (args.output / '.nojekyll').touch()
    print('Draft support-only export created. Do not publish until privacy and contact details are approved.')
