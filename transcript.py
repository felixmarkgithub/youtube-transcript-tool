#!/usr/bin/env python3
"""Fetch YouTube video transcripts from a URL or video ID."""

import sys
import re
from youtube_transcript_api import YouTubeTranscriptApi


def extract_video_id(url_or_id: str) -> str:
    """Extract the video ID from a YouTube URL or return as-is if already an ID."""
    patterns = [
        r"(?:youtube\.com/watch\?.*v=)([a-zA-Z0-9_-]{11})",
        r"(?:youtu\.be/)([a-zA-Z0-9_-]{11})",
        r"(?:youtube\.com/embed/)([a-zA-Z0-9_-]{11})",
        r"(?:youtube\.com/shorts/)([a-zA-Z0-9_-]{11})",
    ]
    for pattern in patterns:
        match = re.search(pattern, url_or_id)
        if match:
            return match.group(1)

    # Assume it's already a video ID
    if re.match(r"^[a-zA-Z0-9_-]{11}$", url_or_id):
        return url_or_id

    raise ValueError(f"Could not extract video ID from '{url_or_id}'")


def fetch_transcript(video_id: str, lang: str = "de") -> str:
    """Fetch transcript for a video, preferring the given language."""
    ytt_api = YouTubeTranscriptApi()
    try:
        transcript = ytt_api.fetch(video_id, languages=[lang, "en"])
    except Exception:
        # Fallback: try fetching whatever is available
        transcript = ytt_api.fetch(video_id)

    lines = [entry.text for entry in transcript.snippets]
    return "\n".join(lines)


def main():
    if len(sys.argv) < 2:
        print("Usage: python transcript.py <youtube-url-or-id> [language]")
        print("Example: python transcript.py https://www.youtube.com/watch?v=dQw4w9WgXcQ de")
        sys.exit(1)

    url_or_id = sys.argv[1]
    lang = sys.argv[2] if len(sys.argv) > 2 else "de"

    video_id = extract_video_id(url_or_id)
    print(f"Fetching transcript for video: {video_id} (language: {lang})\n")

    text = fetch_transcript(video_id, lang)
    print(text)


if __name__ == "__main__":
    main()
