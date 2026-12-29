"""Run locally once to authorize KahaniVerse AI to upload files to your Google Drive.

This uses the Desktop OAuth client already created in Google Cloud.
It prints a refresh token; add that value to GitHub Actions as GOOGLE_REFRESH_TOKEN.
Never commit credentials or paste them into chat.
"""
from getpass import getpass
from google_auth_oauthlib.flow import InstalledAppFlow

SCOPES = ["https://www.googleapis.com/auth/drive"]

def main():
    print("KahaniVerse AI - Google Drive one-time authorization")
    client_id = input("Paste your OAuth Client ID (input is visible): ").strip()
    client_secret = getpass("Paste your OAuth Client Secret (hidden): ").strip()
    if not client_id or not client_secret:
        raise SystemExit("Client ID and Client Secret are required.")

    client_config = {
        "installed": {
            "client_id": client_id,
            "client_secret": client_secret,
            "auth_uri": "https://accounts.google.com/o/oauth2/auth",
            "token_uri": "https://oauth2.googleapis.com/token",
            "redirect_uris": ["http://localhost"],
        }
    }
    flow = InstalledAppFlow.from_client_config(client_config, SCOPES)
    credentials = flow.run_local_server(
        host="localhost",
        port=0,
        access_type="offline",
        prompt="consent",
        authorization_prompt_message="Your browser will open for Google Drive authorization.",
        success_message="Authorization complete. You can close this browser tab.",
    )
    if not credentials.refresh_token:
        raise SystemExit(
            "Google did not return a refresh token. Revoke this app's access in your Google Account "
            "and run this script again, choosing the same Google account."
        )
    print("\nCOPY THE REFRESH TOKEN BELOW INTO GITHUB ACTIONS SECRET: GOOGLE_REFRESH_TOKEN")
    print(credentials.refresh_token)
    print("\nDo not share this token or commit it to the repository.")

if __name__ == "__main__":
    main()
