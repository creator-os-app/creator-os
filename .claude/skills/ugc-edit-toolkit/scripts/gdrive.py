#!/usr/bin/env python3
"""Tiny Google Drive CLI (Drive API v3). Three commands + a two-step sign-in.

  gdrive.py list <folder_id>
  gdrive.py download <file_or_folder_id> <local_path>
  gdrive.py upload <local_file> <folder_id>

Sign-in (Tristen's step, headless):
  gdrive.py auth-url        -> prints a Google link; Tristen opens it and approves
  gdrive.py auth-finish '<the http://localhost... URL his browser lands on>'

Files (never commit): ~/.config/gdrive-cli/client.json (OAuth Desktop client) and token.json.
Scope is full 'drive' so existing takes can be read. Never deletes/moves/renames anything.
"""
import os, sys, io, json, pathlib
os.environ.setdefault("OAUTHLIB_INSECURE_TRANSPORT", "1")  # localhost redirect URL is pasted back, never served
os.environ.setdefault("OAUTHLIB_RELAX_TOKEN_SCOPE", "1")
from google_auth_oauthlib.flow import Flow
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload, MediaFileUpload

SCOPES = ["https://www.googleapis.com/auth/drive"]
CFG = pathlib.Path(os.environ.get("GDRIVE_CLI_HOME", pathlib.Path.home() / ".config/gdrive-cli"))
CLIENT, TOKEN, STATE = CFG / "client.json", CFG / "token.json", CFG / "state.json"
REDIRECT = "http://localhost:8765/"

def flow():
    return Flow.from_client_secrets_file(str(CLIENT), scopes=SCOPES, redirect_uri=REDIRECT)

def auth_url():
    f = flow()
    url, state = f.authorization_url(access_type="offline", prompt="consent")
    STATE.write_text(json.dumps({"cv": f.code_verifier}))
    os.chmod(STATE, 0o600)
    print(url)

def auth_finish(redirected):
    f = flow()
    f.code_verifier = json.loads(STATE.read_text())["cv"]
    f.fetch_token(authorization_response=redirected)
    TOKEN.write_text(f.credentials.to_json()); os.chmod(TOKEN, 0o600)
    STATE.unlink(missing_ok=True)
    print("signed in; token saved")

def svc():
    c = Credentials.from_authorized_user_file(str(TOKEN), SCOPES)
    if not c.valid:
        c.refresh(Request()); TOKEN.write_text(c.to_json())
    return build("drive", "v3", credentials=c, cache_discovery=False)

def ls(s, fid):
    q = f"'{fid}' in parents and trashed=false"
    tok = None
    while True:
        r = s.files().list(q=q, fields="nextPageToken,files(id,name,size,mimeType)", pageSize=200,
                           pageToken=tok, supportsAllDrives=True, includeItemsFromAllDrives=True).execute()
        for f in r["files"]:
            yield f
        tok = r.get("nextPageToken")
        if not tok: break

def cmd_list(fid):
    for f in ls(svc(), fid):
        folder = f["mimeType"].endswith("folder")
        print(f'{f["name"]}{"/" if folder else ""}\t{f["id"]}\t{f.get("size", "-")}')

def dl(s, f, dest):
    dest = pathlib.Path(dest)
    if f["mimeType"].endswith("folder"):
        dest.mkdir(parents=True, exist_ok=True)
        for c in ls(s, f["id"]): dl(s, c, dest / c["name"])
        return
    dest.parent.mkdir(parents=True, exist_ok=True)
    with open(dest, "wb") as fh:
        d = MediaIoBaseDownload(fh, s.files().get_media(fileId=f["id"], supportsAllDrives=True), chunksize=32 << 20)
        done = False
        while not done: _, done = d.next_chunk()
    print(f"downloaded {dest} ({dest.stat().st_size} bytes)")

def cmd_download(fid, path):
    s = svc()
    f = s.files().get(fileId=fid, fields="id,name,mimeType", supportsAllDrives=True).execute()
    p = pathlib.Path(path)
    if p.is_dir(): p = p / f["name"]
    dl(s, f, p)

def cmd_upload(local, folder):
    m = MediaFileUpload(local, resumable=True, chunksize=32 << 20)
    r = svc().files().create(body={"name": os.path.basename(local), "parents": [folder]}, media_body=m,
                             fields="id,name", supportsAllDrives=True).execute()
    print(f'uploaded {r["name"]}\t{r["id"]}')

if __name__ == "__main__":
    a = sys.argv[1:]
    cmds = {"list": (cmd_list, 1), "download": (cmd_download, 2), "upload": (cmd_upload, 2),
            "auth-url": (auth_url, 0), "auth-finish": (auth_finish, 1)}
    if not a or a[0] not in cmds or len(a) - 1 != cmds[a[0]][1]:
        sys.exit(__doc__)
    CFG.mkdir(parents=True, exist_ok=True)
    cmds[a[0]][0](*a[1:])
