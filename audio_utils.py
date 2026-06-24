import sounddevice as sd
import numpy as np
import scipy.io.wavfile as wav
import io

SAMPLE_RATE = 16000  # Whisper works best at 16kHz
CHUNK_DURATION = 5   # seconds per chunk


def record_chunk(duration=CHUNK_DURATION, sample_rate=SAMPLE_RATE):
    """Records a single audio chunk from the microphone and returns WAV bytes"""
    audio_data = sd.rec(
        int(duration * sample_rate),
        samplerate=sample_rate,
        channels=1,
        dtype="int16"
    )
    sd.wait()  # Block until recording is done

    # Convert to WAV bytes in memory
    buffer = io.BytesIO()
    wav.write(buffer, sample_rate, audio_data)
    buffer.seek(0)
    buffer.name = "chunk.wav"
    return buffer


def is_silent(audio_buffer, threshold=500):
    """Check if an audio chunk is mostly silence (to skip empty chunks)"""
    audio_buffer.seek(0)
    rate, data = wav.read(audio_buffer)
    audio_buffer.seek(0)
    volume = np.abs(data).mean()
    return volume < threshold