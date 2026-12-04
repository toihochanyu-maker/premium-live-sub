from pathlib import Path
p=Path("LiveSub/PiP/PiPManager.swift")
s=p.read_text()
old="    public func pictureInPictureControllerWillStartPictureInPicture("
assert old in s
s=s.replace(old,"    public func pictureInPictureControllerDidStartPictureInPicture(")
p.write_text(s)
