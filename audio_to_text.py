import whisper
import os
import ffmpeg
from pydub import AudioSegment

# Manually set FFmpeg binary path
os.environ["PATH"] += os.pathsep + r"C:\Users\Administrator\ffmpeg-2025-06-26-git-09cd38e9d5-essentials_build\ffmpeg-2025-06-26-git-09cd38e9d5-essentials_build\bin"

def convert_to_wav(input_audio_path):
    audio = AudioSegment.from_file(input_audio_path)
    wav_path = os.path.splitext(input_audio_path)[0] + ".wav"
    audio.export(wav_path, format="wav")
    return wav_path

def transcribe_audio(audio_path):
    print("🔄 Converting to WAV format...")
    wav_path = convert_to_wav(audio_path)

    print("🎙️ Transcribing with Whisper model...")
    model = whisper.load_model("base")  
    result = model.transcribe(wav_path)

    return result["text"]
