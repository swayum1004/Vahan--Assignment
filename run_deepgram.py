import os
import sys
import json
from pathlib import Path

from deepgram import (
    DeepgramClient,
    PrerecordedOptions,
    FileSource
)

# =========================================
# SET YOUR API KEY HERE
# =========================================
API_KEY = "YOUR_DEEPGRAM_API_KEY"

# =========================================
# FOLDERS
# =========================================
AUDIO_FOLDER = "audio"
OUTPUT_FOLDER = "outputs/deepgram"

# =========================================
# SUPPORTED AUDIO FORMATS
# =========================================
SUPPORTED_FORMATS = (
    ".ogg",
    ".mpeg",
    ".mp4",
    ".mp3",
    ".wav",
    ".m4a"
)

# =========================================
# CREATE OUTPUT DIRECTORY
# =========================================
os.makedirs(OUTPUT_FOLDER, exist_ok=True)


def transcribe_audio(audio_file_path: str):

    try:

        # Initialize Deepgram client
        deepgram = DeepgramClient(API_KEY)

        # Read audio file
        with open(audio_file_path, "rb") as file:
            buffer_data = file.read()

        # Create payload
        payload: FileSource = {
            "buffer": buffer_data,
        }

        # Configure transcription options
        options = PrerecordedOptions(
            model="nova-2",
            smart_format=True,
            punctuate=True,
            paragraphs=True,
            utterances=True,
            diarize=True,
            language="en",
            timestamps=True,
        )

        # Transcribe file
        response = deepgram.listen.rest.v("1").transcribe_file(
            payload,
            options
        )

        # Extract transcript
        transcript = (
            response["results"]["channels"][0]
            ["alternatives"][0]
            ["transcript"]
        )

        confidence = (
            response["results"]["channels"][0]
            ["alternatives"][0]
            ["confidence"]
        )

        return {
            "transcript": transcript,
            "confidence": confidence,
            "raw_response": response
        }

    except Exception as e:
        print(f"Error transcribing {audio_file_path}: {e}")
        return None


def main():

    # Check audio folder
    if not os.path.exists(AUDIO_FOLDER):
        print(f"Audio folder '{AUDIO_FOLDER}' not found")
        sys.exit(1)

    # Get all audio files
    audio_files = []

    for file in os.listdir(AUDIO_FOLDER):

        file_ext = Path(file).suffix.lower()

        if file_ext in SUPPORTED_FORMATS:
            audio_files.append(file)

    if len(audio_files) == 0:
        print("No supported audio files found")
        sys.exit(1)

    print(f"\nFound {len(audio_files)} audio files\n")

    # Process each audio file
    for file in audio_files:

        audio_path = os.path.join(AUDIO_FOLDER, file)

        print(f"Transcribing: {file}")

        results = transcribe_audio(audio_path)

        if results is None:
            print(f"✗ Failed: {file}\n")
            continue

        # Save JSON output
        output_json = os.path.join(
            OUTPUT_FOLDER,
            f"{Path(file).stem}_deepgram.json"
        )

        with open(output_json, "w", encoding="utf-8") as f:

            json.dump(
                results,
                f,
                indent=2,
                ensure_ascii=False,
                default=str
            )

        # Save TXT transcript
        output_txt = os.path.join(
            OUTPUT_FOLDER,
            f"{Path(file).stem}_deepgram.txt"
        )

        with open(output_txt, "w", encoding="utf-8") as f:

            f.write(results["transcript"])

        print(f"✓ Completed: {file}")
        print(f"Confidence: {results['confidence']:.2%}")
        print("-" * 60)

    print("\nALL FILES PROCESSED\n")


if __name__ == "__main__":
    main()