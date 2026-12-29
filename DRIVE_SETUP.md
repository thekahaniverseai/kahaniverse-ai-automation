# Google Drive upload setup

The daily workflow now has an optional Google Drive upload step. It is skipped safely until the
`GOOGLE_REFRESH_TOKEN` GitHub Actions secret is added.

## One-time authorization (run on your own computer)

1. Install Python 3.10+ if it is not already installed.
2. Open a terminal in a copy of this repository.
3. Install the helper dependency:
   `python -m pip install --upgrade google-auth-oauthlib`
4. Run:
   `python scripts/get_google_refresh_token.py`
5. Enter the Desktop OAuth Client ID when prompted and the Client Secret at the hidden prompt.
6. Complete Google consent in the browser. If Google displays an unverified-app warning, proceed only
   if the app name and Google account are the ones you configured yourself.
7. Copy the refresh token printed in the terminal directly into GitHub:
   Repository → Settings → Secrets and variables → Actions → New repository secret
   Name: `GOOGLE_REFRESH_TOKEN`

Never commit the refresh token, client secret, or any credentials file. Never paste them into chat.

## Existing secrets required

- `GOOGLE_CLIENT_ID`
- `GOOGLE_CLIENT_SECRET`
- `GOOGLE_DRIVE_FOLDER_ID`
- `GOOGLE_REFRESH_TOKEN` (new)

The configured folder ID must identify the Drive folder where you want the generated MP4 uploaded.
The upload step only uploads the generated video; it does not publish to social networks.

## Scope and limitations

The helper requests the Google Drive scope so it can write into the existing folder whose ID is
configured in GitHub. Google may show an unverified-app warning or require additional OAuth
configuration. This workflow cannot bypass Google's consent or verification requirements.
