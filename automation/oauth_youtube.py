"""Create a refresh token locally and verify the selected YouTube channel."""
import argparse
from pathlib import Path

import requests
from google_auth_oauthlib.flow import InstalledAppFlow

parser = argparse.ArgumentParser()
parser.add_argument("client_json", type=Path)
parser.add_argument("channel_id")
args = parser.parse_args()
flow = InstalledAppFlow.from_client_secrets_file(
    str(args.client_json),
    scopes=["https://www.googleapis.com/auth/youtube.upload",
            "https://www.googleapis.com/auth/youtube.readonly"],
    autogenerate_code_verifier=True,
)
credentials = flow.run_local_server(
    host="localhost", port=0, access_type="offline", prompt="consent select_account"
)
response = requests.get(
    "https://www.googleapis.com/youtube/v3/channels",
    params={"part": "id,snippet", "mine": "true"},
    headers={"Authorization": f"Bearer {credentials.token}"},
    timeout=30,
)
response.raise_for_status()
channels = response.json().get("items", [])
if len(channels) != 1 or channels[0]["id"] != args.channel_id:
    raise SystemExit("Yanlış YouTube kanalı seçildi. Token yazdırılmadı.")
if not credentials.refresh_token:
    raise SystemExit("Google refresh token döndürmedi.")
print(f"Kanal doğrulandı — {channels[0]['snippet']['title']}")
print("Bu değeri doğrudan ilgili GitHub Secret alanına yapıştırın:")
print(credentials.refresh_token)
