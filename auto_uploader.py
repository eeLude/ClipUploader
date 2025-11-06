import os
import time
import subprocess
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
import pickle

# === CONFIG ===
TO_COMPRESS_DIR = r"C:\Users\eemil\Videos\auto_uploader\to_compress"
FINISHED_DIR = r"C:\Users\eemil\Videos\auto_uploader\finished_clips"
UPLOADED_FILE = r"C:\Users\eemil\Videos\auto_uploader\uploaded.txt"
CLIENT_SECRET = r"C:\Users\eemil\Videos\auto_uploader\client_secret.json"
TOKEN_FILE = r"C:\Users\eemil\Videos\auto_uploader\token.pickle"
SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]

# === AUTH ===
def authenticate_youtube():
    creds = None
    if os.path.exists(TOKEN_FILE):
        with open(TOKEN_FILE, "rb") as token:
            creds = pickle.load(token)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(CLIENT_SECRET, SCOPES)
            creds = flow.run_local_server(port=0)
        with open(TOKEN_FILE, "wb") as token:
            pickle.dump(creds, token)
    return build("youtube", "v3", credentials=creds)

# === HELPERS ===
def compress_video(input_path, output_path):
    print(f"🎞 Compressing: {os.path.basename(input_path)}")
    ffmpeg_cmd = [
        "ffmpeg", "-y", "-i", input_path,
        "-vcodec", "libx264", "-crf", "28", "-preset", "veryfast", "-acodec", "aac",
        output_path
    ]
    subprocess.run(ffmpeg_cmd, stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT)
    print(f"✅ Compressed: {os.path.basename(output_path)}")

def upload_video(youtube, file_path):
    request = youtube.videos().insert(
        part="snippet,status",
        body={
            "snippet": {
                "title": os.path.basename(file_path),
                "description": "Auto-uploaded clip",
                "tags": ["auto-upload", "clip"],
                "categoryId": "22"
            },
            "status": {"privacyStatus": "private"}
        },
        media_body=MediaFileUpload(file_path)
    )
    response = request.execute()
    print(f"✅ Uploaded: {file_path}")
    return response

# === MAIN ===
def main():
    youtube = authenticate_youtube()
    print(f"🎬 Watching folder: {TO_COMPRESS_DIR}")

    uploaded = set()
    if os.path.exists(UPLOADED_FILE):
        with open(UPLOADED_FILE, "r") as f:
            uploaded = set(line.strip() for line in f if line.strip())

    while True:
        files = [f for f in os.listdir(TO_COMPRESS_DIR) if f.lower().endswith((".mp4", ".mov", ".mkv"))]
        for filename in files:
            input_path = os.path.join(TO_COMPRESS_DIR, filename)
            output_path = os.path.join(FINISHED_DIR, filename)

            if filename not in uploaded:
                compress_video(input_path, output_path)
                upload_video(youtube, output_path)
                uploaded.add(filename)

                with open(UPLOADED_FILE, "a") as f:
                    f.write(filename + "\n")

                os.remove(input_path)
                print(f"🗑 Deleted original: {filename}")

        time.sleep(5)

if __name__ == "__main__":
    main()
