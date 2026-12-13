import os
import re
import shutil
import subprocess
import tempfile
import asyncio
import threading
import queue
import json
from datetime import datetime

import requests
import speech_recognition as sr
import sounddevice as sd
import edge_tts
from playsound import playsound
import pyautogui
import pyperclip
import pygetwindow as gw

# ============================================
# AKASH AI - ENGLISH PERSONAL VOICE ASSISTANT
# ============================================

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "qwen3:8b"

SAMPLE_RATE = 16000
RECORD_SECONDS = 7
VOICE = "en-IN-PrabhatNeural"  # English (India), male voice

WHATSAPP_BETA_APP_ID = (
    r"shell:AppsFolder\5319275A.51895FA4EA97F_cv1g1gvanyjgm!App"
)

pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0.25

# Global audio/session locks prevent overlapping voice playback and concurrent AI answers.
AUDIO_PLAYBACK_LOCK = threading.Lock()
STREAM_RESPONSE_LOCK = threading.Lock()


# ============================================
# TEXT TO SPEECH - ENGLISH
# ============================================

async def generate_voice(text, output_file):
    communicate = edge_tts.Communicate(
        text,
        VOICE,
        rate="-3%",
        pitch="+0Hz"
    )
    await communicate.save(output_file)


def speak(text):
    print("\nAKASH AI:", text)
    temp_file = None
    try:
        fd, temp_file = tempfile.mkstemp(suffix=".mp3")
        os.close(fd)
        asyncio.run(generate_voice(text, temp_file))
        with AUDIO_PLAYBACK_LOCK:
            playsound(temp_file)
    except Exception as error:
        print("Voice Error:", error)
    finally:
        if temp_file and os.path.exists(temp_file):
            try:
                os.remove(temp_file)
            except OSError as error:
                print("Temporary file cleanup error:", error)


# ============================================
# SPEECH RECOGNITION - ENGLISH ONLY
# ============================================

def listen():
    recognizer = sr.Recognizer()
    print("\nAKASH AI is listening... Speak in English.")

    try:
        recording = sd.rec(
            int(RECORD_SECONDS * SAMPLE_RATE),
            samplerate=SAMPLE_RATE,
            channels=1,
            dtype="int16"
        )
        sd.wait()

        audio_data = sr.AudioData(recording.tobytes(), SAMPLE_RATE, 2)
        print("Recognizing your voice...")
        text = recognizer.recognize_google(audio_data, language="en-IN")
        print("You:", text)
        return text.strip()

    except sr.UnknownValueError:
        print("Speech was not understood.")
        speak("Sorry, I could not understand. Please say that again in English.")
        return ""
    except sr.RequestError as error:
        print("Speech Recognition Error:", error)
        speak("There is a problem with the speech recognition service. Please check your internet connection.")
        return ""
    except Exception as error:
        print("Microphone Error:", error)
        speak("There is a microphone problem. Please check your microphone.")
        return ""


def listen_for_answer(prompt):
    speak(prompt)
    return listen().lower().strip()


def is_yes(text):
    text = text.lower().strip()
    return bool(re.search(r"\b(yes|yeah|yep|sure|correct|confirm|send it|go ahead)\b", text))


def is_no(text):
    text = text.lower().strip()
    return bool(re.search(r"\b(no|nope|cancel|don't|do not|not correct|stop)\b", text))


# ============================================
# WHATSAPP VOICE MESSAGING - ENGLISH
# ============================================

def extract_whatsapp_details(command):
    """Extract contact and message from one complete spoken command.

    Examples:
      open WhatsApp and send message to Rahul hello bro how are you
      send WhatsApp message to Rahul Sharma saying hello bro

    Without an explicit separator, the first word after 'to' is treated as
    the contact name and the remaining words as the message. For multi-word
    contact names, use 'saying' or a colon before the message.
    """
    text = command.strip()
    prefix_pattern = (
        r"(?:send|write|compose)\s+(?:a\s+)?"
        r"(?:whatsapp\s+)?(?:message|msg|text)\s+to\s+"
    )
    match = re.search(prefix_pattern, text, flags=re.IGNORECASE)
    if not match:
        return "", ""

    remainder = text[match.end():].strip()
    if not remainder:
        return "", ""

    # Clear separators support multi-word saved contact names.
    separator = re.search(
        r"\s+(?:saying|that says|message is|with message)\s+|\s*:\s*|,\s*",
        remainder,
        flags=re.IGNORECASE
    )
    if separator:
        contact_name = remainder[:separator.start()].strip(" ,.!?:;")
        message = remainder[separator.end():].strip()
    else:
        # Natural one-line command: 'to Rahul hello bro kahan ho'
        parts = remainder.split(maxsplit=1)
        if len(parts) < 2:
            return parts[0].strip(" ,.!?:;"), ""
        contact_name, message = parts[0], parts[1]

    contact_name = contact_name.strip(" ,.!?:;")
    message = message.strip().strip('"')
    return contact_name, message

def is_whatsapp_message_command(user_input):
    text = user_input.lower()
    has_whatsapp = "whatsapp" in text
    has_action = any(word in text for word in [
        "message", "msg", "send", "text"
    ])
    return has_whatsapp and has_action


def get_whatsapp_window():
    """Find the WhatsApp desktop window, preferring the Beta window."""
    windows = [w for w in gw.getAllWindows() if w.title and "whatsapp" in w.title.lower()]
    if not windows:
        return None
    beta = [w for w in windows if "beta" in w.title.lower()]
    return beta[0] if beta else windows[0]


def activate_whatsapp():
    """Restore, maximize and focus WhatsApp before sending keyboard input."""
    window = get_whatsapp_window()
    if window is None:
        raise RuntimeError("WhatsApp window was not found")

    try:
        if window.isMinimized:
            window.restore()
        window.activate()
        pyautogui.sleep(0.7)
        if not window.isMaximized:
            window.maximize()
        pyautogui.sleep(0.7)
        window.activate()
        pyautogui.sleep(0.5)
    except Exception as error:
        raise RuntimeError(f"Could not focus WhatsApp: {error}")

    return window


def open_whatsapp_beta():
    os.startfile(WHATSAPP_BETA_APP_ID)
    pyautogui.sleep(5)
    # Give Windows time to create/show the app window.
    for _ in range(10):
        window = get_whatsapp_window()
        if window is not None:
            activate_whatsapp()
            return
        pyautogui.sleep(1)
    raise RuntimeError("WhatsApp Beta did not open or its window was not detected")


def search_whatsapp_contact(contact_name):
    """Search for an English saved contact name and open the result."""
    activate_whatsapp()
    pyautogui.hotkey("ctrl", "f")
    pyautogui.sleep(0.8)
    pyautogui.hotkey("ctrl", "a")
    pyperclip.copy(contact_name)
    pyautogui.hotkey("ctrl", "v")
    pyautogui.sleep(2)
    pyautogui.press("enter")
    pyautogui.sleep(2)
    activate_whatsapp()


def click_whatsapp_message_box():
    """Click inside the message composer using WhatsApp's real window bounds."""
    window = activate_whatsapp()
    left, top, width, height = window.left, window.top, window.width, window.height
    if width < 500 or height < 400:
        raise RuntimeError("WhatsApp window is too small or not maximized")

    # The composer is near the bottom of the WhatsApp chat window.
    x = left + int(width * 0.55)
    y = top + int(height * 0.94)
    pyautogui.click(x, y)
    pyautogui.sleep(0.4)


def handle_whatsapp_command(user_input):
    if not is_whatsapp_message_command(user_input):
        return False

    try:
        contact_name, message = extract_whatsapp_details(user_input)

        if not contact_name or not message:
            speak(
                "I could not identify both the contact and message. "
                "Please say: open WhatsApp and send message to Rahul hello bro. "
                "For a multi-word contact name, say the name followed by saying and then the message."
            )
            return True

        speak(f"Opening WhatsApp and preparing your message for {contact_name}.")
        open_whatsapp_beta()
        search_whatsapp_contact(contact_name)

        # Prepare the message in the chat. No message is sent at this stage.
        click_whatsapp_message_box()
        pyperclip.copy(message)
        pyautogui.hotkey("ctrl", "v")
        pyautogui.sleep(0.8)

        # This is the only confirmation required in the one-command workflow.
        confirmation = listen_for_answer(
            f"I have prepared this message for {contact_name}: {message}. "
            "Should I send it? Say yes to send or no to cancel."
        )

        if is_yes(confirmation) and not is_no(confirmation):
            # TTS and microphone use may change window focus; restore WhatsApp.
            click_whatsapp_message_box()
            pyautogui.press("enter")
            pyautogui.sleep(1)
            speak(f"The message has been sent to {contact_name}.")
        else:
            click_whatsapp_message_box()
            pyautogui.hotkey("ctrl", "a")
            pyautogui.press("backspace")
            speak("Cancelled. The message was not sent.")

    except pyautogui.FailSafeException:
        speak("The automation was stopped for safety. No message was sent by this action.")
    except Exception as error:
        print("WhatsApp Automation Error:", repr(error))
        speak(
            "I could not complete the WhatsApp action. "
            "Please make sure WhatsApp is open and try again."
        )

    return True


# ============================================
# WINDOWS APPLICATION LAUNCHER
# ============================================

def open_application(user_input):
    if handle_whatsapp_command(user_input):
        return True

    text = user_input.lower().strip()
    app_commands = {
        "whatsapp_beta": ["whatsapp beta", "beta whatsapp"],
        "whatsapp": ["whatsapp"],
        "chrome": ["google chrome", "chrome"],
        "calculator": ["calculator", "calc"],
        "notepad": ["notepad"],
        "vscode": ["visual studio code", "vs code", "vscode"],
        "explorer": ["file explorer", "explorer"]
    }
    open_words = ["open", "launch", "start", "show"]

    if not any(word in text for word in open_words):
        return False

    app_name = None
    for app, keywords in app_commands.items():
        if any(keyword in text for keyword in keywords):
            app_name = app
            break

    if app_name is None:
        speak("I could not identify the application name.")
        return True

    try:
        if app_name in ["whatsapp_beta", "whatsapp"]:
            os.startfile(WHATSAPP_BETA_APP_ID)
            spoken_name = "WhatsApp Beta"
        elif app_name == "chrome":
            chrome_path = shutil.which("chrome")
            if not chrome_path:
                possible_paths = [
                    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
                    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
                    os.path.expandvars(r"%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe")
                ]
                chrome_path = next((p for p in possible_paths if os.path.isfile(p)), None)
            if chrome_path:
                subprocess.Popen([chrome_path])
            else:
                raise FileNotFoundError("Chrome not found")
            spoken_name = "Google Chrome"
        elif app_name == "calculator":
            subprocess.Popen(["calc.exe"])
            spoken_name = "Calculator"
        elif app_name == "notepad":
            subprocess.Popen(["notepad.exe"])
            spoken_name = "Notepad"
        elif app_name == "vscode":
            code_path = shutil.which("code")
            if not code_path:
                raise FileNotFoundError("VS Code not found in PATH")
            subprocess.Popen([code_path])
            spoken_name = "Visual Studio Code"
        elif app_name == "explorer":
            subprocess.Popen(["explorer.exe"])
            spoken_name = "File Explorer"
        else:
            return False

        speak(f"Opening {spoken_name}.")
        return True
    except Exception as error:
        print("App Launcher Error:", error)
        speak(f"Sorry, I could not open {app_name}.")
        return True


# ============================================
# DATE AND TIME HANDLER - ENGLISH
# ============================================

def handle_time_date(user_input):
    text = user_input.lower().strip()
    now = datetime.now()

    if any(k in text for k in ["what day", "which day", "day is it", "today's day"]):
        speak(now.strftime("Today is %A, %B %d, %Y."))
        return True
    if any(k in text for k in ["date", "today's date", "current date", "what is the date"]):
        speak(now.strftime("Today's date is %B %d, %Y."))
        return True
    if any(k in text for k in ["time", "what time", "current time"]):
        speak(now.strftime("The current time is %I:%M %p."))
        return True
    return False


# ============================================
# AI BRAIN - OLLAMA QWEN (ENGLISH ONLY)
# ============================================

def ask_akash_ai(user_message):
    system_prompt = """
You are AKASH AI, a personal AI assistant created by Akash.
Your name is AKASH AI. Never call yourself Jarvis or Qwen.
LANGUAGE RULE: Always understand and respond in clear, natural English only.
Do not reply in Hindi, Hinglish, or Devanagari script, even if the input contains them.
Keep spoken answers concise, accurate, and useful.
Never claim to perform actions you have not actually performed.
"""
    prompt = f"{system_prompt}\n\nUser: {user_message}\n\nAKASH AI:"
    data = {
        "model": MODEL_NAME,
        "prompt": prompt,
        "stream": False,
        "think": False,
        "options": {"temperature": 0.4, "num_predict": 200}
    }

    try:
        response = requests.post(OLLAMA_URL, json=data, timeout=120)
        response.raise_for_status()
        return response.json().get("response", "").strip()
    except requests.exceptions.ConnectionError:
        return "Ollama is not connected. Please check that Ollama is running."
    except requests.exceptions.Timeout:
        return "The AI response is taking too long. Please try again."
    except requests.exceptions.RequestException as error:
        print("Ollama Error:", error)
        return "I could not get a response from the AI server."


# ============================================
# STREAMING AI + SENTENCE-WISE VOICE RESPONSE
# ============================================

def ask_akash_ai_streaming(user_message):
    system_prompt = """
You are AKASH AI, a personal AI assistant created by Akash.
Your name is AKASH AI. Never call yourself Jarvis or Qwen.
Always understand and respond in clear, natural English only.
Do not reply in Hindi, Hinglish, or Devanagari script.
Keep spoken answers concise, accurate, and useful.
Never claim to perform actions you have not actually performed.
"""
    prompt = f"{system_prompt}\n\nUser: {user_message}\n\nAKASH AI:"
    data = {
        "model": MODEL_NAME,
        "prompt": prompt,
        "stream": True,
        "think": False,
        "options": {"temperature": 0.4, "num_predict": 512}
    }

    try:
        with requests.post(OLLAMA_URL, json=data, stream=True, timeout=(10, 120)) as response:
            response.raise_for_status()
            for line in response.iter_lines():
                if not line:
                    continue
                result = json.loads(line)
                token = result.get("response", "")
                if token:
                    yield token
                if result.get("done"):
                    break
    except requests.exceptions.ConnectionError:
        yield "Ollama is not connected. Please check that Ollama is running."
    except requests.exceptions.Timeout:
        yield "The AI response is taking too long. Please try again."
    except requests.exceptions.RequestException as error:
        print("Ollama Error:", error)
        yield "I could not get a response from the AI server."
    except (ValueError, json.JSONDecodeError) as error:
        print("Ollama stream parsing error:", error)
        yield "I received an invalid response from the AI server."


def clean_text_for_speech(text):
    """Remove Markdown/formatting characters from speech while preserving words."""
    if not text:
        return ""

    # Convert Markdown links to their visible label: [label](url) -> label
    text = re.sub(r'\[([^\]]+)\]\([^)]*\)', r'\1', text)
    # Remove code fences and inline code markers.
    text = text.replace("```", " ").replace("`", "")
    # Remove Markdown heading, emphasis, strike-through, and quote markers.
    text = re.sub(r'(?m)^\s{0,3}#{1,6}\s*', '', text)
    text = re.sub(r'\*{1,3}|_{1,3}|~~', '', text)
    text = re.sub(r'(?m)^\s*>\s*', '', text)
    # Remove list markers without removing hyphens inside ordinary words.
    text = re.sub(r'(?m)^\s*[-+*]\s+', '', text)
    # Remove common leftover Markdown brackets / separators.
    text = re.sub(r'[\[\]{}|]', ' ', text)
    # Normalize whitespace so TTS doesn't pause oddly around formatting.
    text = re.sub(r'\s+', ' ', text).strip()
    return text


def _ask_and_speak_streaming_session(user_message):
    """
    Stream Ollama text while pipelining Edge-TTS generation and audio playback.
    TTS prepares the next audio chunk while the playback thread speaks the
    current chunk, reducing pauses between sentences.
    """
    sentence_queue = queue.Queue()
    playback_queue = queue.Queue()
    sentence_buffer = ""
    full_response = []

    def tts_worker():
        """Generate audio files ahead of playback."""
        while True:
            sentence = sentence_queue.get()
            try:
                if sentence is None:
                    playback_queue.put(None)
                    return

                sentence = clean_text_for_speech(sentence)
                if not sentence:
                    continue

                temp_file = None
                try:
                    fd, temp_file = tempfile.mkstemp(suffix=".mp3")
                    os.close(fd)
                    asyncio.run(generate_voice(sentence, temp_file))
                    playback_queue.put(temp_file)
                    temp_file = None  # playback worker owns cleanup now
                except Exception as error:
                    print("\\nTTS generation error:", error)
                finally:
                    if temp_file and os.path.exists(temp_file):
                        try:
                            os.remove(temp_file)
                        except OSError:
                            pass
            finally:
                sentence_queue.task_done()

    def playback_worker():
        """Play ready audio files without blocking TTS generation."""
        while True:
            audio_file = playback_queue.get()
            try:
                if audio_file is None:
                    return

                try:
                    with AUDIO_PLAYBACK_LOCK:
                        playsound(audio_file)
                except Exception as error:
                    print("\\nAudio playback error:", error)
                finally:
                    if os.path.exists(audio_file):
                        try:
                            os.remove(audio_file)
                        except OSError:
                            pass
            finally:
                playback_queue.task_done()

    tts_thread = threading.Thread(target=tts_worker, daemon=False)
    playback_thread = threading.Thread(target=playback_worker, daemon=False)
    tts_thread.start()
    playback_thread.start()

    print("\\nAKASH AI: ", end="", flush=True)

    try:
        for token in ask_akash_ai_streaming(user_message):
            print(token, end="", flush=True)
            full_response.append(token)
            sentence_buffer += token

            # Flush complete sentences immediately. This regex uses a single
            # backslash in the raw pattern so it matches whitespace correctly.
            parts = re.split(r'(?<=[.!?])\s+', sentence_buffer)
            if len(parts) > 1:
                completed_sentences = parts[:-1]
                sentence_buffer = parts[-1]
                for sentence in completed_sentences:
                    sentence = sentence.strip()
                    if sentence:
                        sentence_queue.put(sentence)

            # Also flush a clause early for long sentences, so the first voice
            # chunk does not wait for a full stop. Preserve natural punctuation.
            words = sentence_buffer.split()
            if len(words) >= 18:
                clause_match = re.search(r'[,;:]\s+', sentence_buffer)
                if clause_match and len(sentence_buffer[:clause_match.start()].split()) >= 7:
                    phrase = sentence_buffer[:clause_match.start()].strip()
                    remainder = sentence_buffer[clause_match.end():].strip()
                    if phrase:
                        sentence_queue.put(phrase + ",")
                    sentence_buffer = remainder
                elif len(words) >= 26:
                    phrase_words = words[:20]
                    sentence_queue.put(" ".join(phrase_words))
                    sentence_buffer = " ".join(words[20:])

        if sentence_buffer.strip():
            sentence_queue.put(sentence_buffer.strip())

    finally:
        # Finish TTS generation first; its sentinel then ends playback.
        sentence_queue.put(None)
        sentence_queue.join()
        tts_thread.join()

        playback_queue.join()
        playback_thread.join()

    print()
    return "".join(full_response).strip()



def ask_and_speak_streaming(user_message):
    """Run one complete streamed response at a time to prevent answer overlap."""
    with STREAM_RESPONSE_LOCK:
        return _ask_and_speak_streaming_session(user_message)


# ============================================
# MAIN PROGRAM
# ============================================

def main():
    print("\n" + "=" * 48)
    print("                 AKASH AI")
    print("          YOUR ENGLISH VOICE ASSISTANT")
    print("=" * 48)
    speak("Hello Akash. I am AKASH AI. How can I help you?")

    while True:
        print("\n-----------------------------------")
        print("Press ENTER to speak in English")
        print("Type EXIT to close AKASH AI")
        print("-----------------------------------")

        user_input = input("You: ").strip()
        if user_input.lower() in ["exit", "quit", "bye"]:
            speak("Goodbye, Akash. See you next time.")
            break
        if not user_input:
            user_input = listen()
        if not user_input:
            continue
        if user_input.lower() in ["exit", "quit", "bye"]:
            speak("Goodbye, Akash.")
            break

        if open_application(user_input):
            continue
        if handle_time_date(user_input):
            continue

        print("\nAKASH AI is thinking...")
        ask_and_speak_streaming(user_input)


if __name__ == "__main__":
    main()
