
import speech_recognition as sr
import webbrowser
import pyttsx3
import music_library
import requests
import os
from openai import OpenAI

recognizer = sr.Recognizer()
recognizer.dynamic_energy_threshold = True
recognizer.pause_threshold = 0.8

engine = pyttsx3.init()

newsapi = os.getenv("NEWS_API_KEY")


def speak(text):
    print("Jarvis:", text)
    engine.say(text)
    engine.runAndWait()


def aiprocess(command):
    client = OpenAI()  # Reads OPENAI_API_KEY from environment

    completion = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {
                "role": "system",
                "content": "You are Jarvis, a helpful virtual assistant."
            },
            {"role": "user", "content": command}
        ]
    )

    return completion.choices[0].message.content


def processCommand(c):
    command = c.lower().strip()

    if "open google" in command:
        webbrowser.open("https://google.com")

    elif "open facebook" in command:
        webbrowser.open("https://facebook.com")

    elif "open youtube" in command:
        webbrowser.open("https://youtube.com")

    elif "open linkedin" in command:
        webbrowser.open("https://linkedin.com")

    elif command.startswith("play "):
        song = command.split(maxsplit=1)[1]

        if song in music_library.music:
            webbrowser.open(music_library.music[song])
        else:
            speak("Sorry boss, song not found in your library.")

    elif "news" in command:
        if not newsapi:
            speak("News API key is missing.")
            return

        try:
            url = (
                "https://newsapi.org/v2/top-headlines"
                f"?country=us&apiKey={newsapi}"
            )

            response = requests.get(url, timeout=10)
            data = response.json()

            if data.get("status") == "ok":
                articles = data.get("articles", [])

                speak("Here are the top headlines.")

                for i, article in enumerate(articles[:5], start=1):
                    title = article.get("title")

                    if title:
                        print(f"{i}. {title}")
                        speak(title)
            else:
                speak("Sorry boss, I couldn't fetch the news.")

        except requests.RequestException:
            speak("News service is unavailable.")

    else:
        try:
            output = aiprocess(c)
            speak(output)

        except Exception as e:
            print("AI Error:", e)
            speak("Sorry boss, AI service is unavailable.")


if __name__ == "__main__":
    speak("Initializing Jarvis.")

    while True:
        print("\nWaiting for wake word...")

        try:
            with sr.Microphone() as source:
                print("Adjusting microphone...")
                recognizer.adjust_for_ambient_noise(
                    source, duration=1
                )

                print("Listening for hello...")
                audio = recognizer.listen(
                    source,
                    timeout=5,
                    phrase_time_limit=4
                )

            word = recognizer.recognize_google(audio)
            print("You said:", word)

            if word.lower().strip() == "hello":
                speak("Yes boss")

                with sr.Microphone() as source:
                    recognizer.adjust_for_ambient_noise(
                        source, duration=0.5
                    )

                    print("Jarvis Active... Speak your command")

                    audio = recognizer.listen(
                        source,
                        timeout=5,
                        phrase_time_limit=8
                    )

                command = recognizer.recognize_google(audio)
                print("Command:", command)

                processCommand(command)

        except sr.WaitTimeoutError:
            print("No speech detected. Try again.")

        except sr.UnknownValueError:
            print("Sorry, I couldn't understand your voice.")

        except sr.RequestError as e:
            print("Speech Recognition Error:", e)

        except KeyboardInterrupt:
            speak("Goodbye boss.")
            break

        except Exception as e:
            print("Error:", e)
