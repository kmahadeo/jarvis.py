import os
from native_audio import understand_command
import speech_recognition as sr
import pyttsx3
import pywhatkit
import datetime
import wikipedia
import pyjokes

listener = sr.Recognizer()
engine = pyttsx3.init()
voices = engine.getProperty('voices')
engine.setProperty('voice', voices[0].id)


def talk(text):
    engine.say(text)
    engine.runAndWait()


def take_command():
    try:
        with sr.Microphone() as source:
            print('Listening...')
            if os.getenv('JARVIS_AUDIO') == 'openai':
                key = os.getenv('OPENAI_API_KEY')
                if not key:
                    raise ValueError('Missing OPENAI_API_KEY')
                voice = listener.listen(source, phrase_time_limit=20)
                return understand_command(voice.get_wav_data(convert_rate=16000, convert_width=2), key)
            voice = listener.listen(source)
            command = listener.recognize_google(voice)
            command = command.lower()
            if 'jarvis' in command:
                command = command.replace('jarvis', '', 1).strip(' ,')
                talk(command)
                return command
    except Exception as error:
        print('Voice request failed:', type(error).__name__)
    return ''


def wishme():
    hour = int(datetime.datetime.now().hour)
    if 0 <= hour < 12:
        pyttsx3.speak("Good Morning! How can I help you?")

    elif 12 <= hour < 18:
        pyttsx3.speak("Good Afternoon! What can I do for you?")

    else:
        pyttsx3.speak("Good Evening! How may I assist you?")


def run_jarvis():
    command = take_command()
    if not command:
        return
    intent, _, argument = command.partition(' ')
    if os.getenv('JARVIS_AUDIO') != 'openai':
        for verb in ('play', 'time', 'search', 'who', 'what', 'where'):
            if verb in command.split():
                intent, argument = verb, command.partition(verb)[2].strip()
                break
    if intent == 'play' and argument:
        talk('Playing ' + argument)
        pywhatkit.playonyt(argument)
    elif intent == 'search' and argument:
        pywhatkit.search(argument)
    elif intent == 'time':
        time = datetime.datetime.now().strftime('%I:%M %p')
        talk('The current time is ' + time)
    elif intent in ('who', 'what', 'where') and argument:
        talk(wikipedia.summary(argument, 2))
    elif any(word in command for word in ('funny', 'joke', 'sarcastic', 'silly', 'bored')):
        joke = pyjokes.get_joke()
        talk(joke)
        print(joke)
    else:
        talk('Could you please repeat that?')


if __name__ == '__main__':
    if os.getenv('JARVIS_AUDIO') == 'openai':
        if not os.getenv('OPENAI_API_KEY'):
            raise SystemExit('Native audio requires OPENAI_API_KEY')
        print('Native audio enabled. Each microphone clip goes to OpenAI, including clips without a wake word.')
    while True:
        wishme()
        run_jarvis()
