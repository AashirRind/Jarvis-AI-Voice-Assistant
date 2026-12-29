
import sounddevice as sd
import numpy as np

print("Available audio devices:")
print(sd.query_devices())

print("\nRecording for 5 seconds. Speak now!")

audio = sd.rec(
    int(5 * 16000),
    samplerate=16000,
    channels=1
)

sd.wait()

volume = np.max(np.abs(audio))

print("Maximum sound level:", volume)

if volume < 0.01:
    print("Microphone is receiving very little sound!")
else:
    print("Microphone is receiving audio!")
