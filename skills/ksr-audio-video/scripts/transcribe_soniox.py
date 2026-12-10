"""Print timestamped speech from an audio file with Soniox: transcribe_soniox.py <audio> <offset seconds> [language hints, comma separated].

Reads the API key from SONIOX_API_KEY. Deletes the uploaded file and the transcription from Soniox before exiting.
"""
import json
import os
import sys
import time
import urllib.error
import urllib.request
import uuid

API = "https://api.soniox.com/v1"
MODEL = "stt-async-v6"
KEY = os.environ["SONIOX_API_KEY"]


def call(method, path, body=None, content_type="application/json"):
    if content_type == "application/json" and body is not None:
        body = json.dumps(body).encode()
    request = urllib.request.Request(API + path, data=body, method=method)
    request.add_header("Authorization", f"Bearer {KEY}")
    if body is not None:
        request.add_header("Content-Type", content_type)
    with urllib.request.urlopen(request, timeout=300) as response:
        data = response.read()
    return json.loads(data) if data else None


def upload(path):
    boundary = uuid.uuid4().hex
    with open(path, "rb") as f:
        audio = f.read()
    body = (
        f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="{os.path.basename(path)}"\r\n'
        "Content-Type: application/octet-stream\r\n\r\n"
    ).encode() + audio + f"\r\n--{boundary}--\r\n".encode()
    return call("POST", "/files", body, f"multipart/form-data; boundary={boundary}")["id"]


def transcribe(file_id, hints):
    request = {"model": MODEL, "file_id": file_id, "enable_speaker_diarization": True}
    if hints:
        request["language_hints"] = hints
    transcription = call("POST", "/transcriptions", request)
    while transcription["status"] not in ("completed", "error"):
        time.sleep(2)
        transcription = call("GET", f"/transcriptions/{transcription['id']}")
    return transcription


def lines(tokens):
    """Group word pieces into lines at sentence ends, pauses over a second and speaker changes."""
    line = []
    for token in tokens:
        if line and (token["start_ms"] - line[-1]["end_ms"] > 1000 or token.get("speaker") != line[-1].get("speaker")):
            yield line
            line = []
        line.append(token)
        if token["text"].strip().endswith((".", "?", "!", "।")):
            yield line
            line = []
    if line:
        yield line


def main():
    audio, offset = sys.argv[1], float(sys.argv[2])
    hints = sys.argv[3].split(",") if len(sys.argv) > 3 and sys.argv[3] else []
    file_id = upload(audio)
    transcription = None
    try:
        transcription = transcribe(file_id, hints)
        if transcription["status"] == "error":
            sys.exit(f"soniox: {transcription.get('error_message')}")
        tokens = call("GET", f"/transcriptions/{transcription['id']}/transcript")["tokens"]
    finally:
        if transcription:
            call("DELETE", f"/transcriptions/{transcription['id']}")
        call("DELETE", f"/files/{file_id}")
    speakers = len({t.get("speaker") for t in tokens}) > 1
    for line in lines(tokens):
        text = "".join(t["text"] for t in line).strip()
        if not text:
            continue
        if speakers:
            text = f"S{line[0]['speaker']}: {text}"
        print(f"[{line[0]['start_ms'] / 1000 + offset:.1f}s-{line[-1]['end_ms'] / 1000 + offset:.1f}s] {text}")


if __name__ == "__main__":
    try:
        main()
    except urllib.error.HTTPError as e:
        sys.exit(f"soniox: HTTP {e.code} {e.read().decode(errors='replace')}")
