import os
import json
import pandas as pd

# =========================================
# FOLDERS
# =========================================

DEEPGRAM_FOLDER = "outputs/deepgram"
WHISPER_FOLDER = "outputs/whisper"

# =========================================
# STORE ROWS
# =========================================

rows = []

# =========================================
# READ DEEPGRAM FILES
# =========================================

for dg_file in os.listdir(DEEPGRAM_FOLDER):

    if dg_file.endswith(".json"):

        dg_path = os.path.join(DEEPGRAM_FOLDER, dg_file)

        with open(dg_path, "r", encoding="utf-8") as f:
            dg_data = json.load(f)

        # =========================================
        # EXTRACT FILENAME
        # =========================================

        # Deepgram filename may not exist in some JSONs
        original_file = dg_data.get("file", dg_file)

        # =========================================
        # EXTRACT DEEPGRAM TRANSCRIPT
        # =========================================

        deepgram_transcript = (
            dg_data["results"]["channels"][0]
            ["alternatives"][0]
            ["transcript"]
        )

        # =========================================
        # MATCH WHISPER FILE
        # using first 5-6 lowercase chars
        # =========================================

        dg_prefix = original_file[:6].lower()

        whisper_transcript = ""

        for wh_file in os.listdir(WHISPER_FOLDER):

            if wh_file.endswith(".json"):

                wh_prefix = wh_file[:6].lower()

                if dg_prefix == wh_prefix:

                    wh_path = os.path.join(
                        WHISPER_FOLDER,
                        wh_file
                    )

                    with open(wh_path, "r", encoding="utf-8") as wf:
                        wh_data = json.load(wf)

                    whisper_transcript = wh_data.get(
                        "transcript",
                        ""
                    )

                    break

        # =========================================
        # CREATE ROW
        # =========================================

        rows.append({
            "file": original_file,
            "locality": "",
            "ground_truth": "",
            "deepgram": deepgram_transcript,
            "whisper": whisper_transcript
        })

# =========================================
# CREATE DATAFRAME
# =========================================

df = pd.DataFrame(rows)

# =========================================
# SAVE CSV
# =========================================

df.to_csv(
    "comparison.csv",
    index=False,
    encoding="utf-8"
)

print("\ncomparison.csv created successfully\n")