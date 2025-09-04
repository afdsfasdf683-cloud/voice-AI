import speech_recognition as sr
import pyttsx3
import requests
import json
import re
import os
import webbrowser
import time
import pywhatkit
import datetime

# === Configuration ===
API_KEY = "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"   # replace with your valid OpenRouter key
API_URL = "https://openrouter.ai/api/v1/chat/completions"

HEADERS = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json",
    "HTTP-Referer": "http://localhost",
    "X-Title": "Bhai Assistant"
}

# Optional: weather API key (get free from https://openweathermap.org)
WEATHER_KEY = "your_openweather_api_key"

# === Initialize TTS Engine ===
engine = pyttsx3.init()
engine.setProperty("rate", 180)
engine.setProperty("volume", 1.0)
voices = engine.getProperty('voices')
engine.setProperty('voice', voices[1].id if len(voices) > 1 else voices[0].id)

# === Initialize Recognizer ===
recognizer = sr.Recognizer()

# === Speak Function ===
def speak(text):
    print("💬 Assistant:", text)
    engine.say(text)
    engine.runAndWait()

# === Listen Function ===
def listen():
    with sr.Microphone() as source:
        recognizer.adjust_for_ambient_noise(source, duration=0.3)
        print("🎤 Listening...")
        try:
            audio = recognizer.listen(source, timeout=6, phrase_time_limit=8)
            print("🔍 Recognizing...")
            query = recognizer.recognize_google(audio, language='en-IN')
            print("🙋 You said:", query)
            return query
        except sr.WaitTimeoutError:
            print("⏱️ Timeout: You didn’t speak in time.")
            return None
        except sr.UnknownValueError:
            print("❌ Could not understand audio.")
            return None
        except sr.RequestError as e:
            print(f"❌ Could not request results; {e}")
            return None

# === Clean AI Response ===
def clean_response(text):
    text = re.sub(r'\\n|\n|\r', ' ', text)
    text = re.sub(r'[*_#>\[\]{}|]', '', text)
    text = re.sub(r'\s{2,}', ' ', text)
    return text.strip()

# === Talk to OpenRouter AI ===
def chat_with_ai(prompt):
    try:
        data = {
            "model": "openai/gpt-4o-mini",   # changed to stable model
            "messages": [
                {"role": "system", "content": "You are Bhai, an intelligent AI assistant."},
                {"role": "user", "content": prompt}
            ]
        }
        response = requests.post(API_URL, headers=HEADERS, data=json.dumps(data))
        if response.status_code == 200:
            result = response.json()
            raw_answer = result["choices"][0]["message"]["content"]
            return clean_response(raw_answer)
        else:
            print("❌ API Error:", response.status_code, response.text)
            return "invalid"
    except Exception as e:
        print("❌ Exception:", str(e))
        return "invalid"

# === Utility Commands ===
def tell_time():
    now = datetime.datetime.now().strftime("%I:%M %p")
    speak(f"The time is {now}")

def tell_date():
    today = datetime.date.today().strftime("%A, %B %d, %Y")
    speak(f"Today is {today}")

def get_weather(city="Delhi"):
    if not WEATHER_KEY or WEATHER_KEY.startswith("your_"):
        speak("Weather API key not set. Please configure it first.")
        return
    try:
        url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={WEATHER_KEY}&units=metric"
        res = requests.get(url)
        data = res.json()
        if data["cod"] == 200:
            temp = data["main"]["temp"]
            desc = data["weather"][0]["description"]
            speak(f"The temperature in {city} is {temp}°C with {desc}")
        else:
            speak("Sorry, I couldn't fetch the weather.")
    except Exception:
        speak("Error fetching weather.")

def open_chrome():
    speak("Opening Chrome.")
    os.system("start chrome")

def open_whatsapp():
    speak("Opening WhatsApp.")
    os.system("start whatsapp:")

def search_google(query):
    speak(f"Searching Google for {query}")
    webbrowser.open(f"https://www.google.com/search?q={query}")

def play_youtube(query):
    speak(f"Playing {query} on YouTube.")
    try:
        pywhatkit.playonyt(query)
    except:
        speak("Sorry, I couldn't play the video.")

# === Folder & Drive Access ===
def open_folder(path):
    """Open a folder path in File Explorer"""
    try:
        if os.path.exists(path):
            speak(f"Opening folder {path}")
            os.startfile(path)
        else:
            speak("Sorry, that folder does not exist.")
    except Exception as e:
        speak(f"Error opening folder: {str(e)}")

def open_drive(drive_letter="C"):
    """Open a drive like C:, D:, etc."""
    try:
        path = f"{drive_letter.upper()}:\\"
        if os.path.exists(path):
            speak(f"Opening {drive_letter.upper()} drive.")
            os.startfile(path)
        else:
            speak(f"Drive {drive_letter.upper()} is not available.")
    except Exception as e:
        speak(f"Error opening drive {drive_letter}: {str(e)}")

def close_explorer():
    """Close all File Explorer windows"""
    try:
        os.system("taskkill /f /im explorer.exe")
        os.system("start explorer.exe")  # restart Explorer so taskbar etc. stays
        speak("Closed all folder windows.")
    except Exception as e:
        speak(f"Error closing folders: {str(e)}")

# === Main Loop ===
if __name__ == "__main__":
    speak("Hello, I am Bhai. Say 'Bhai' to activate me.")

    while True:
        print("🕒 Waiting for wake word 'Bhai'...")
        wake_input = listen()

        if wake_input and "bhai" in wake_input.lower():
            speak("Yes Dear? I am listening...")

            while True:  # Stay active until user says stop
                command = listen()

                if not command:
                    speak("Sorry, I didn’t catch that. Please repeat.")
                    continue

                cmd = command.lower()
                print(f"📌 Command received: {cmd}")

                # --- Exit wake mode ---
                if any(word in cmd for word in ["exit", "quit", "stop", "bye"]):
                    speak("Okay, going back to sleep. Say 'Bhai' to wake me again.")
                    break

                # --- System Commands ---
                elif "shutdown" in cmd:
                    speak("Shutting down the system.")
                    os.system("shutdown /s /t 1")
                    exit()

                elif "time" in cmd:
                    tell_time()

                elif "date" in cmd:
                    tell_date()

                elif "weather" in cmd:
                    words = cmd.split()
                    city = words[-1] if len(words) > 1 else "Delhi"
                    get_weather(city)

                elif "chrome" in cmd:
                    open_chrome()

                elif "whatsapp" in cmd:
                    open_whatsapp()

                elif "search" in cmd or "google" in cmd:
                    search_query = cmd.replace("search", "").replace("google", "").strip()
                    if search_query:
                        search_google(search_query)
                    else:
                        speak("What should I search for?")

                elif "youtube" in cmd or "play" in cmd:
                    yt_query = cmd.replace("play", "").replace("open", "").replace("youtube", "").strip()
                    if yt_query:
                        play_youtube(yt_query)
                    else:
                        speak("Which video do you want to play?")

                # --- Folder / Drive Access ---
                elif "open folder" in cmd:
                    folder_name = cmd.replace("open folder", "").strip()
                    if folder_name:
                        special_folders = {
                            "downloads": os.path.join(os.path.expanduser("~"), "Downloads"),
                            "documents": os.path.join(os.path.expanduser("~"), "Documents"),
                            "desktop": os.path.join(os.path.expanduser("~"), "Desktop"),
                            "pictures": os.path.join(os.path.expanduser("~"), "Pictures"),
                            "music": os.path.join(os.path.expanduser("~"), "Music"),
                            "videos": os.path.join(os.path.expanduser("~"), "Videos")
                        }
                        if folder_name in special_folders:
                            open_folder(special_folders[folder_name])
                        else:
                            open_folder(folder_name)  # Try direct path
                    else:
                        speak("Which folder do you want me to open?")

                elif "open drive" in cmd:
                    drive_letter = cmd.replace("open drive", "").strip()
                    if drive_letter:
                        open_drive(drive_letter[0])  # Only first letter (C, D, E)
                    else:
                        speak("Please tell me which drive to open, like C or D.")

                elif "close folder" in cmd or "close drive" in cmd:
                    close_explorer()

                # --- Default: AI ---
                else:
                    response = chat_with_ai(command)
                    if response and "invalid" not in response.lower():
                        speak(response)
                    else:
                        speak("Sorry, I couldn’t process that.")
