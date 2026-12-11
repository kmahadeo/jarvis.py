# Jarvis voice input

Default input uses the existing Google speech recognizer. To opt into direct audio understanding, set `OPENAI_API_KEY` in the process environment and launch with `JARVIS_AUDIO=openai python main.py`. This uses billable GPT-6.3 Astra Responses requests.

Each utterance (up to 20 seconds) goes to OpenAI, including background audio and clips without a wake word. Use only where everyone agrees. The model checks the wake word after upload. Commands are limited to the existing play, time, search, question and joke actions. An API failure does not forward audio to another provider. Unset `JARVIS_AUDIO` to revert.

Run `python -m unittest test_native_audio` for offline contract tests. For a device check, try “Jarvis time” and a phrase without “Jarvis”. Only the first should give the time.
