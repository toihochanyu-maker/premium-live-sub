# V6.14 device failure
Both floating and in-app subtitles stop at 2:40. Session rotation alone did not solve the failure. Verify actual build patch application and version before further testing. Inspect ReplayKit extension, IPC receiver, app lifecycle and ASR separately; add independent counters and timestamps for each stage. Do not infer root cause from elapsed time alone.
