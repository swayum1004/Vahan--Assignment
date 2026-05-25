import whisper
import os
import json

model = whisper.load_model("base")

audio_folder = "audio"
output_folder = "outputs/whisper"

os.makedirs(output_folder, exist_ok=True)

for file in os.listdir(audio_folder):
    if file.endswith((".wav", ".ogg", ".mp3", ".mp4", ".mpeg")):

        result = model.transcribe(os.path.join(audio_folder, file))

        with open(f"{output_folder}/{file}.json", "w") as f:
            json.dump({
                "file": file,
                "transcript": result["text"]
            }, f, indent=2)

        print(file, "DONE")