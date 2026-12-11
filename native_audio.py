"""Opt-in, one utterance at a time. Never forward failed audio to another provider."""
import base64
import json
import re
import urllib.request

PROMPT = (
    "Listen for a person addressing Jarvis directly. Return only their spoken "
    "command starting with jarvis. Use one of play, time, search, who, what, "
    "where or joke followed by the spoken argument if needed. Do not answer "
    "the question. Return NONE for background speech, ambiguity or no wake word."
)


def understand_command(wav, key):
    if not key:
        raise ValueError("OPENAI_API_KEY is required for native audio")
    if not wav or len(wav) > 2_000_000:
        raise ValueError("Invalid audio size")
    data = base64.b64encode(wav).decode("ascii")
    body = {
        "model": "gpt-6.3-astra", "store": False,
        "reasoning": {"effort": "low"}, "max_output_tokens": 1024,
        "input": [{"role": "user", "content": [
            {"type": "input_audio", "audio_url": "data:audio/wav;base64," + data},
            {"type": "input_text", "text": PROMPT},
        ]}],
    }
    request = urllib.request.Request(
        "https://api.openai.com/v1/responses",
        data=json.dumps(body).encode(),
        headers={"Authorization": "Bearer " + key, "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        result = json.load(response)
    if result.get("status") != "completed":
        raise ValueError("Incomplete audio response")
    texts = [c.get("text") for item in result["output"] if item.get("type") == "message"
             for c in item["content"] if c.get("type") == "output_text"]
    if len(texts) != 1 or not isinstance(texts[0], str):
        return ""
    command = texts[0].strip().lower()
    match = re.fullmatch(r"jarvis[ ,]+(time|joke|(?:play|search|who|what|where) [^\r\n]{1,180})", command)
    return match[1] if match else ""
