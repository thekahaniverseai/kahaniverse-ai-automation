"""Upload the generated short video to the configured Google Drive folder."""
import os
from datetime import datetime, timezone
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

VIDEO = Path("output/kahaniverse-short.mp4")
SCOPES = ["https://www.googleapis.com/auth/drive"]

def main():
    refresh_token = os.environ.get("GOOGLE_REFRESH_TOKEN", "").strip()
    if not refresh_token:
        print("Google Drive upload skipped: GOOGLE_REFRESH_TOKEN is not set yet.")
        return

    client_id = os.environ.get("GOOGLE_CLIENT_ID", "").strip()
    client_secret = os.environ.get("GOOGLE_CLIENT_SECRET", "").strip()
    folder_id = os.environ.get("GOOGLE_DRIVE_FOLDER_ID", "").strip()
    if not all((client_id, client_secret, folder_id)):
        raise RuntimeError(
            "Google Drive upload requires GOOGLE_CLIENT_ID, GOOGLE_CLIENT_SECRET, "
            "GOOGLE_DRIVE_FOLDER_ID, and GOOGLE_REFRESH_TOKEN GitHub secrets."
        )
    if not VIDEO.is_file():
        raise FileNotFoundError(f"Generated video not found: {VIDEO}")

    credentials = Credentials(
        token=None,
        refresh_token=refresh_token,
        token_uri="https://oauth2.googleapis.com/token",
        client_id=client_id,
        client_secret=client_secret,
        scopes=SCOPES,
    )
    credentials.refresh(Request())
    drive = build("drive", "v3", credentials=credentials, cache_discovery=False)

    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S_UTC")
    filename = f"KahaniVerse_AI_{timestamp}.mp4"
    media = MediaFileUpload(str(VIDEO), mimetype="video/mp4", resumable=True)
    uploaded = drive.files().create(
        body={"name": filename, "parents": [folder_id]},
        media_body=media,
        fields="id,name,webViewLink",
        supportsAllDrives=True,
    ).execute()
    print(f"Google Drive upload successful: {uploaded.get('name')}")
    print(f"Drive file ID: {uploaded.get('id')}")
    if uploaded.get("webViewLink"):
        print(f"Drive link: {uploaded['webViewLink']}")

if __name__ == "__main__":
    main()
