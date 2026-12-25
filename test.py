import os
from dotenv import load_dotenv

load_dotenv()

from utils.audio_processor import process_input
from core.transcriber import transcribe_all


print("KEY LOADED:", bool(os.getenv("SARVAM_API_KEY")))
print("CWD:", os.getcwd())


source = "https://www.youtube.com/watch?v=tplWXd_T7YQ"
language = "hinglish"  # Change to "english" to test Whisper

chunks = process_input(source)
transcript = transcribe_all(chunks, language=language)

print("\n=== TRANSCRIPT ===\n")
print(transcript)