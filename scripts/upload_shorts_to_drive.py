"""Upload generated MP4s to Drive using a Shared-Drive service account or OAuth My Drive."""
import json, os
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

def client():
    raw=os.getenv("GOOGLE_SERVICE_ACCOUNT_JSON","").strip()
    if raw:
        from google.oauth2 import service_account
        info=json.loads(raw)
        creds=service_account.Credentials.from_service_account_info(info,scopes=["https://www.googleapis.com/auth/drive"])
        return build("drive","v3",credentials=creds,cache_discovery=False),"service-account"
    if os.getenv("GOOGLE_REFRESH_TOKEN"):
        from google.auth.transport.requests import Request
        from google.oauth2.credentials import Credentials
        creds=Credentials(token=None,refresh_token=os.environ["GOOGLE_REFRESH_TOKEN"],token_uri="https://oauth2.googleapis.com/token",client_id=os.environ["GOOGLE_CLIENT_ID"],client_secret=os.environ["GOOGLE_CLIENT_SECRET"],scopes=["https://www.googleapis.com/auth/drive"])
        creds.refresh(Request())
        return build("drive","v3",credentials=creds,cache_discovery=False),"oauth"
    raise RuntimeError("Set GOOGLE_SERVICE_ACCOUNT_JSON for Shared Drive or existing OAuth secrets for personal My Drive.")

def main():
    parent=os.getenv("GOOGLE_DRIVE_FOLDER_ID","").strip()
    if not parent: raise RuntimeError("GOOGLE_DRIVE_FOLDER_ID is required")
    date=datetime.now(ZoneInfo("Asia/Kolkata")).strftime("%Y-%m-%d")
    day=Path("output")/date; videos=sorted(day.glob("*.mp4"))
    if not 1<=len(videos)<=3: raise RuntimeError(f"Expected 1-3 MP4s in {day}, found {len(videos)}")
    drive,auth=client()
    q=f"name='{date}' and mimeType='application/vnd.google-apps.folder' and '{parent}' in parents and trashed=false"
    found=drive.files().list(q=q,fields="files(id,name)",pageSize=10,corpora="allDrives",supportsAllDrives=True,includeItemsFromAllDrives=True).execute().get("files",[])
    if found: folder_id=found[0]["id"]
    else: folder_id=drive.files().create(body={"name":date,"mimeType":"application/vnd.google-apps.folder","parents":[parent]},fields="id",supportsAllDrives=True).execute()["id"]
    for video in videos:
        media=MediaFileUpload(str(video),mimetype="video/mp4",resumable=True)
        f=drive.files().create(body={"name":video.name,"parents":[folder_id]},media_body=media,fields="id,name,webViewLink",supportsAllDrives=True).execute()
        print(f"Uploaded {f.get('name')} {f.get('webViewLink','')}")
    print(f"Drive upload complete for {date}; {len(videos)} video(s); auth={auth}.")
if __name__=="__main__": main()
