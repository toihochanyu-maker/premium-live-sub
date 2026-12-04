from pathlib import Path
p=Path("LiveSub/IPC/AudioSocketServer.swift")
s=p.read_text()
old="            clientFD = fd"
assert old in s
s=s.replace(old,old+"\n            var readTimeout = timeval(tv_sec: 8, tv_usec: 0)\n            setsockopt(fd, SOL_SOCKET, SO_RCVTIMEO, &readTimeout, socklen_t(MemoryLayout<timeval>.size))",1)
p.write_text(s)
p=Path("LiveSubBroadcast/SampleHandler.swift")
s=p.read_text()
old='        logger.info("Broadcast resumed")'
assert old in s
s=s.replace(old,old+"\n        client.disconnect()\n        isConnected = false",1)
p.write_text(s)
p=Path("LiveSub/Speech/SpeechRecognizer.swift")
s=p.read_text()
old="if isRecognizing && now - streamStarted >= 50"
assert old in s
s=s.replace(old,"if isRecognizing && (now - streamStarted >= 50 || (now - lastCallback >= 15 && now - streamStarted >= 15))",1)
p.write_text(s)
