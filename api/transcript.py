"""Vercel serverless function for fetching YouTube transcripts."""

import json
import sys
import os
from http.server import BaseHTTPRequestHandler

# Add parent dir so we can import our modules
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from transcript import extract_video_id, fetch_transcript
from summarizer import summarize


class handler(BaseHTTPRequestHandler):
    def do_POST(self):
        content_length = int(self.headers.get("Content-Length", 0))
        body = json.loads(self.rfile.read(content_length))

        url = body.get("url", "").strip()
        lang = body.get("lang", "de").strip()

        if not url:
            self._send(400, {"error": "Bitte eine YouTube-URL eingeben."})
            return

        try:
            video_id = extract_video_id(url)
        except (ValueError, SystemExit):
            self._send(400, {"error": "Ungültige YouTube-URL."})
            return

        try:
            text = fetch_transcript(video_id, lang)
            summary = summarize(text, lang)
            self._send(200, {
                "transcript": text,
                "summary": summary,
                "video_id": video_id,
            })
        except Exception as e:
            self._send(500, {"error": f"Transcript konnte nicht geladen werden: {e}"})

    def _send(self, code, data):
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(data).encode())
