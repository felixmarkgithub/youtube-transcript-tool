"""Summarize text using Ollama (local) with extractive fallback."""

import json
import re
import urllib.request
from collections import Counter

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "qwen3:4b"

STOP_WORDS = frozenset(
    "i me my myself we our ours ourselves you your yours yourself yourselves "
    "he him his himself she her hers herself it its itself they them their "
    "theirs themselves what which who whom this that these those am is are was "
    "were be been being have has had having do does did doing a an the and but "
    "if or because as until while of at by for with about against between "
    "through during before after above below to from up down in out on off "
    "over under again further then once here there when where why how all both "
    "each few more most other some such no nor not only own same so than too "
    "very s t can will just don should now d ll m o re ve y ain aren couldn "
    "didn doesn hadn hasn haven isn let ma mightn mustn needn shan shouldn "
    "wasn weren won wouldn could would also really like going got get go know "
    "right well yeah yes okay oh actually basically essentially thing things "
    "want one two three much many even still just gonna wanna".split()
)


def summarize(text: str, lang: str = "de") -> str:
    """Try Ollama first, fall back to extractive summary."""
    result = _ollama_summarize(text, lang)
    if result:
        return result
    return _extractive_summarize(text)


def _ollama_summarize(text: str, lang: str) -> str | None:
    """Summarize using local Ollama. Returns None on failure."""
    prompt = (
        f"Fasse den folgenden YouTube-Video-Transcript in 3-5 prägnanten Bullet Points "
        f"auf {'Deutsch' if lang == 'de' else 'Englisch'} zusammen. "
        f"Antworte NUR mit den Bullet Points, keine Einleitung.\n\n"
        f"Transcript:\n{text[:8000]}"
    )

    payload = json.dumps({
        "model": MODEL,
        "prompt": prompt,
        "stream": False,
        "options": {"temperature": 0.3},
    }).encode()

    req = urllib.request.Request(
        OLLAMA_URL,
        data=payload,
        headers={"Content-Type": "application/json"},
    )

    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            data = json.loads(resp.read())
            return data.get("response")
    except Exception:
        return None


def _extractive_summarize(text: str, num_sentences: int = 5) -> str:
    """Fallback: pick top sentences by word frequency."""
    sentences = _split_sentences(text)
    if len(sentences) <= num_sentences:
        return text

    all_words = _tokenize(text)
    freq = Counter(all_words)
    max_freq = max(freq.values()) if freq else 1
    for w in freq:
        freq[w] /= max_freq

    scored = []
    for i, sentence in enumerate(sentences):
        words = _tokenize(sentence)
        score = sum(freq.get(w, 0) for w in words) / (len(words) + 1)
        scored.append((score, i, sentence))

    top = sorted(scored, key=lambda x: x[0], reverse=True)[:num_sentences]
    top_in_order = sorted(top, key=lambda x: x[1])
    return " ".join(s for _, _, s in top_in_order)


def _split_sentences(text: str) -> list[str]:
    text = re.sub(r"\n+", " ", text)
    sentences = re.split(r"(?<=[.!?])\s+", text)
    merged = []
    for s in sentences:
        s = s.strip()
        if not s:
            continue
        if merged and len(merged[-1].split()) < 5:
            merged[-1] += " " + s
        else:
            merged.append(s)
    return [s for s in merged if len(s.split()) >= 4]


def _tokenize(text: str) -> list[str]:
    words = re.findall(r"[a-zA-ZäöüßÄÖÜ]{3,}", text.lower())
    return [w for w in words if w not in STOP_WORDS]
