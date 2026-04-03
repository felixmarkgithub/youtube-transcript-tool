"""Vercel serverless function — Flask app as WSGI handler."""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from flask import Flask, request, jsonify, send_file

from transcript import extract_video_id, fetch_transcript
from summarizer import summarize

app = Flask(__name__)

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


@app.route("/")
def index():
    return send_file(os.path.join(PROJECT_ROOT, "index.html"))


@app.route("/favicon.svg")
def favicon():
    return send_file(os.path.join(PROJECT_ROOT, "favicon.svg"), mimetype="image/svg+xml")


@app.route("/api/transcript", methods=["POST"])
def api_transcript():
    data = request.get_json()
    url = data.get("url", "").strip()
    lang = data.get("lang", "de").strip()

    if not url:
        return jsonify({"error": "Bitte eine YouTube-URL eingeben."}), 400

    try:
        video_id = extract_video_id(url)
    except (ValueError, SystemExit):
        return jsonify({"error": "Ungültige YouTube-URL."}), 400

    try:
        text = fetch_transcript(video_id, lang)
        summary = summarize(text, lang)
        return jsonify({"transcript": text, "summary": summary, "video_id": video_id})
    except Exception as e:
        return jsonify({"error": f"Transcript konnte nicht geladen werden: {e}"}), 500
