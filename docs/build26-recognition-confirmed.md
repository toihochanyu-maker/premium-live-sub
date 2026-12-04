# Confirmed device symptom
User confirms both Japanese recognition and Vietnamese translation freeze at 90 seconds on build 26. Prioritize ReplayKit packet continuity and SpeechRecognizer restart lifecycle over translation fallback and PiP layout. Distinguish incoming audio stall from recognition callback stall using timestamps and counters. Root cause remains unverified.
