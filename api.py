import threading

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

import main as akash


# ============================================
# AKASH AI - FASTAPI BACKEND
# ============================================

app = FastAPI(
    title="AKASH AI API",
    description="Personal AI Assistant Backend",
    version="1.0.0"
)


# ============================================
# CORS CONFIGURATION
# ============================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============================================
# ASSISTANT STATE
# ============================================

assistant_active = False
assistant_thread = None

state_lock = threading.Lock()


# ============================================
# VOICE ASSISTANT LOOP
# ============================================

def voice_assistant_loop():

    global assistant_active

    print("AKASH AI Voice Assistant Started")

    while assistant_active:

        try:

            # Listen to user voice
            user_input = akash.listen()

            if not user_input:
                continue

            print("USER COMMAND:", user_input)

            # Exit command
            if user_input.lower().strip() in [
                "exit",
                "quit",
                "bye",
                "stop listening"
            ]:

                akash.speak("Bye Akash.")

                assistant_active = False
                break

            # Smart App Launcher
            if akash.open_application(user_input):
                continue

            # Time and Date Handler
            if akash.handle_time_date(user_input):
                continue

            # ========================================
            # STREAMING AI RESPONSE + SPEECH
            # ========================================

            print("AKASH AI is generating and speaking...")

            # IMPORTANT:
            # This function streams AI response and
            # starts speech before the complete answer.
            akash.ask_and_speak_streaming(user_input)

            print("AKASH AI response completed.")

        except Exception as error:

            print("AKASH AI Error:", error)


# ============================================
# HOME API
# ============================================

@app.get("/")
async def root():

    return {
        "name": "AKASH AI",
        "status": "online"
    }


# ============================================
# SYSTEM STATUS API
# ============================================

@app.get("/api/status")
async def system_status():

    return {
        "ai_core": "online",
        "voice_engine": "active" if assistant_active else "ready",
        "model": akash.MODEL_NAME
    }


# ============================================
# START VOICE ASSISTANT
# ============================================

@app.post("/api/voice/start")
async def start_voice():

    global assistant_active, assistant_thread

    with state_lock:

        if assistant_active:

            return {
                "status": "already_running",
                "message": "AKASH AI is already listening"
            }

        assistant_active = True

        assistant_thread = threading.Thread(
            target=voice_assistant_loop,
            daemon=True
        )

        assistant_thread.start()

    return {
        "status": "started",
        "message": "AKASH AI voice assistant started"
    }


# ============================================
# STOP VOICE ASSISTANT
# ============================================

@app.post("/api/voice/stop")
async def stop_voice():

    global assistant_active

    assistant_active = False

    return {
        "status": "stopped",
        "message": "AKASH AI voice assistant stopped"
    }