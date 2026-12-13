<div align="center">

<!-- Header Banner -->
<h1>🎙️ AKASH AI — Personal AI Voice Assistant</h1>

<p>
  <strong>A Privacy-First Personal AI Voice Assistant Powered by Local LLMs (Ollama), Low-Latency Streaming Neural Speech, Windows Automation & Dual Desktop/Web Interfaces</strong>
</p>

<p>
  <em>Built with Python, FastAPI, Ollama (<code>qwen3:8b</code>), Edge-TTS, CustomTkinter, React, TypeScript & Tauri</em>
</p>

<p>
  <a href="#-project-overview">Overview</a> •
  <a href="#-features">Features</a> •
  <a href="#-project-architecture">Architecture</a> •
  <a href="#-step-by-step-installation-guide">Installation</a> •
  <a href="#-usage-instructions">Usage</a> •
  <a href="#-future-roadmap">Roadmap</a>
</p>

<!-- Colorful Technology Badges -->
<p>
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python" />
  <img src="https://img.shields.io/badge/FastAPI-0.165-009688?style=for-the-badge&logo=fastapi&logoColor=white" alt="FastAPI" />
  <img src="https://img.shields.io/badge/Ollama-qwen3%3A8b-000000?style=for-the-badge&logo=ollama&logoColor=white" alt="Ollama" />
  <img src="https://img.shields.io/badge/Edge--TTS-Neural%20Voice-0078D4?style=for-the-badge&logo=microsoftedge&logoColor=white" alt="Edge TTS" />
  <img src="https://img.shields.io/badge/CustomTkinter-6.0-1F6AA5?style=for-the-badge&logo=python&logoColor=white" alt="CustomTkinter" />
</p>
<p>
  <img src="https://img.shields.io/badge/React-19.3-61DAFB?style=for-the-badge&logo=react&logoColor=black" alt="React" />
  <img src="https://img.shields.io/badge/TypeScript-6.0-3178C6?style=for-the-badge&logo=typescript&logoColor=white" alt="TypeScript" />
  <img src="https://img.shields.io/badge/Vite-8.4-646CFF?style=for-the-badge&logo=vite&logoColor=white" alt="Vite" />
  <img src="https://img.shields.io/badge/Tauri-v2-FFC131?style=for-the-badge&logo=tauri&logoColor=black" alt="Tauri" />
  <img src="https://img.shields.io/badge/Platform-Windows%2010%2F11-0078D6?style=for-the-badge&logo=windows&logoColor=white" alt="Windows" />
  <img src="https://img.shields.io/badge/Status-Under%20Development-FF9800?style=for-the-badge" alt="Status: Under Development" />
</p>

</div>

---

## 🌟 Project Overview

**AKASH AI** is a modular, Windows-focused **Personal AI Voice Assistant** built in Python that combines **local Large Language Model (LLM) inference via Ollama** with **real-time streaming Text-to-Speech**, **English voice recognition**, **Windows desktop automation**, and **multiple interactive user interfaces**.

Instead of waiting for a full LLM paragraph to finish generating before speaking, AKASH AI uses a multi-threaded **sentence-pipelined streaming engine** (`main.py`) that converts completed sentences and clauses into natural neural speech while the model is still streaming tokens—significantly reducing perceived response latency.

> [!NOTE]
> **Development Status:** AKASH AI is currently **under active development** (`v1.0.0` prototype). Core voice intelligence, streaming speech, FastAPI backend, CustomTkinter desktop GUI, and React/Tauri dashboard controls are implemented and usable locally, while additional assistant capabilities and UI synchronization features remain on the roadmap.

---

## 🧠 About AKASH AI

AKASH AI is designed to give you a responsive, customizable desktop assistant without locking your AI reasoning behind paid cloud LLM APIs:

- **Local Reasoning First:** Prompts are routed to your local **Ollama** server (`http://localhost:11434/api/generate`) running **`qwen3:8b`** with concise English-only system instructions.
- **Three Ways to Interact:**
  1. **Web & Desktop Command Center (`akash-ai-ui` + `api.py`)** — A dark-themed React + TypeScript + Tauri v2 interface that starts/stops the FastAPI voice assistant engine.
  2. **Cyber Intelligence Desktop GUI (`frontend.py`)** — A standalone Python CustomTkinter desktop app featuring an animated core canvas, live conversation view, system log console, quick actions, and microphone trigger.
  3. **Terminal Voice & Text CLI (`main.py`)** — A lightweight command-line loop supporting both typed queries and hands-free microphone input.
- **Practical Desktop Actions:** Beyond Q&A, AKASH AI can launch common Windows applications, tell the current date/day/time, and draft WhatsApp Beta messages with mandatory voice confirmation before sending.

---

## ✨ Features

### 🎙️ Voice & Streaming Speech Engine (`main.py`)

- 🗣️ **Low-Latency Streaming TTS Pipeline:** Streams tokens from Ollama and dispatches completed sentences (or long clauses at 18+ / 26+ words) into a multi-threaded `sentence_queue` → `playback_queue` pipeline so Edge-TTS generates the next audio chunk while the previous chunk plays.
- 🧹 **Speech-Safe Text Cleaning:** Strips Markdown links, code fences, headings, emphasis symbols, list bullets, and brackets (`clean_text_for_speech`) so spoken responses sound natural.
- 🔊 **Natural Neural Voice (`edge-tts`):** Uses Microsoft Edge Neural TTS (`en-IN-PrabhatNeural`) with temporary `.mp3` generation and automatic cleanup, protected by `AUDIO_PLAYBACK_LOCK` and `STREAM_RESPONSE_LOCK` to prevent overlapping speech.
- 🎤 **Microphone Speech Recognition:** Captures 16 kHz mono audio (`sounddevice`, 7-second capture window) and transcribes English speech via `SpeechRecognition` (`recognize_google` with `en-IN`).

### 🤖 Local AI & Task Automation (`main.py`)

- 🧠 **Local LLM via Ollama (`qwen3:8b`):** Supports both single-shot (`ask_akash_ai`) and token-streaming (`ask_akash_ai_streaming`) inference with `think: False` for fast spoken replies.
- 💬 **Voice-Guided WhatsApp Beta Messaging:**
  - Extracts contact names and messages from natural commands (e.g., _"open WhatsApp and send message to Rahul hello bro"_ or _"send WhatsApp message to Rahul Sharma saying hello bro"_).
  - Opens/focuses the Windows WhatsApp Beta app, searches the contact, pastes the message into the composer, and **waits for explicit spoken `"yes"` or `"no"` confirmation** before sending.
- 🚀 **Windows Application Launcher:** Opens **WhatsApp / WhatsApp Beta**, **Google Chrome**, **Calculator**, **Notepad**, **Visual Studio Code**, and **File Explorer** from natural voice or text commands (`open`, `launch`, `start`, `show`).
- 🕒 **Instant Date, Day & Time Handler:** Answers time, date, and day-of-week queries locally without invoking the LLM.

### 🖥️ API, GUI & Frontend Interfaces

- ⚡ **FastAPI REST Backend (`api.py`):** Thread-safe assistant state management with `/`, `/api/status`, `/api/voice/start`, and `/api/voice/stop` endpoints and CORS configured for Vite (`localhost:5173`).
- 🎨 **Cyber Intelligence GUI (`frontend.py`):** CustomTkinter dark HUD with an animated core visualizer, live clock, quick-access buttons, text input dock, microphone button, and real-time system log panel.
- 🌐 **React + TypeScript + Tauri v2 UI (`akash-ai-ui/`):** Sleek glowing orb dashboard with `ACTIVATE AKASH AI` / `STOP LISTENING` controls and optional native Windows packaging via Tauri v2.
- 🧪 **Audio Diagnostic Utilities:** Includes `test_voice.py` (offline Windows SAPI5 check via `pyttsx3`) and `test_edge_voice.py` (`edge-tts` neural voice check).

---

## 🛠️ Technology Stack

### 🐍 Backend, AI & Automation (Python)

| Technology                              | Version / Config          | Role in AKASH AI                                            |
| :-------------------------------------- | :------------------------ | :---------------------------------------------------------- |
| **Python**                              | `3.10+`                   | Core programming language                                   |
| **Ollama (`qwen3:8b`)**                 | Local HTTP API (`:11434`) | Local LLM inference (streaming & non-streaming)             |
| **FastAPI**                             | `0.165.2`                 | REST API server exposing voice control & status endpoints   |
| **Uvicorn**                             | `0.56.0`                  | ASGI server running `api.py`                                |
| **Edge-TTS**                            | `7.4.2`                   | Neural Text-to-Speech (`en-IN-PrabhatNeural`)               |
| **SpeechRecognition**                   | `3.18.0`                  | Speech-to-Text transcription (`recognize_google`)           |
| **sounddevice**                         | `0.5.6`                   | 16 kHz mono microphone recording                            |
| **playsound**                           | `1.2.2`                   | Audio playback for generated TTS `.mp3` files               |
| **pyttsx3**                             | `2.99`                    | Offline Windows SAPI5 voice diagnostic (`test_voice.py`)    |
| **Requests**                            | `2.34.2`                  | HTTP client for Ollama API streaming requests               |
| **CustomTkinter**                       | `6.0.0`                   | Standalone dark-mode Python desktop GUI (`frontend.py`)     |
| **PyAutoGUI / PyGetWindow / Pyperclip** | Used in `main.py`         | Window focus, keyboard/mouse automation & clipboard pasting |
| **pywin32 / pypiwin32**                 | `312` / `223`             | Windows platform integration                                |

### 🌐 Frontend & Desktop Shell (`akash-ai-ui`)

| Technology           | Version    | Role in AKASH AI                                              |
| :------------------- | :--------- | :------------------------------------------------------------ |
| **React**            | `^19.3.1`  | Component-based web dashboard UI                              |
| **TypeScript**       | `~6.0.3`   | Type-safe frontend application code                           |
| **Vite**             | `^8.4.0`   | Fast frontend dev server & bundler (`localhost:5173`)         |
| **Tauri CLI / Core** | `^2.13.0`  | Lightweight Rust-backed native desktop shell (`com.akash.ai`) |
| **ESLint**           | `^10.15.0` | Frontend code linting                                         |

---

## 🏗️ Project Architecture

AKASH AI separates its **core voice & AI engine (`main.py`)** from its **REST API layer (`api.py`)** and **user interfaces (`akash-ai-ui/` & `frontend.py`)**.

```mermaid
flowchart TB
    subgraph UI["🖥️ User Interfaces"]
        WEB["React + Vite + Tauri Dashboard<br/>(akash-ai-ui/src/App.tsx)<br/>localhost:5173"]
        CTK["CustomTkinter Desktop GUI<br/>(frontend.py)"]
        CLI["Terminal CLI<br/>(python main.py)"]
    end

    subgraph API["⚡ REST Control Layer"]
        FASTAPI["FastAPI Server (api.py)<br/>GET / | GET /api/status<br/>POST /api/voice/start | POST /api/voice/stop"]
    end

    subgraph CORE["🧠 Core Voice & AI Engine (main.py)"]
        STT["listen()<br/>sounddevice + SpeechRecognition"]
        ROUTER["Command Router<br/>WhatsApp | App Launcher | Date/Time"]
        STREAM["ask_and_speak_streaming()<br/>sentence_queue → tts_worker → playback_queue"]
    end

    subgraph SERVICES["🔌 Local & External Services"]
        OLLAMA["Ollama Local Server<br/>http://localhost:11434/api/generate<br/>Model: qwen3:8b"]
        TTS["Microsoft Edge-TTS<br/>en-IN-PrabhatNeural + playsound"]
        WIN["Windows OS & Apps<br/>WhatsApp Beta, Chrome, VS Code,<br/>Calculator, Notepad, Explorer"]
    end

    WEB -->|"HTTP POST /api/voice/*"| FASTAPI
    FASTAPI -->|"Background Daemon Thread"| STT
    CTK -->|"Direct Python Calls"| STT
    CTK -->|"ask_akash_ai() / speak()"| STREAM
    CLI -->|"Interactive Loop"| STT

    STT --> ROUTER
    ROUTER -->|"App / WhatsApp Commands"| WIN
    ROUTER -->|"General Queries"| STREAM
    STREAM <-->|"Streaming JSON Tokens"| OLLAMA
    STREAM -->|"Sentence Chunks"| TTS
```

### 🔌 Backend API Endpoints (`api.py`)

| Method | Endpoint           | Description                                                                  |
| :----- | :----------------- | :--------------------------------------------------------------------------- |
| `GET`  | `/`                | Health check returning `{"name": "AKASH AI", "status": "online"}`            |
| `GET`  | `/api/status`      | Returns `ai_core`, `voice_engine` (`active` / `ready`), and active `model`   |
| `POST` | `/api/voice/start` | Starts `voice_assistant_loop()` in a daemon thread (guarded by `state_lock`) |
| `POST` | `/api/voice/stop`  | Signals the active voice assistant loop to stop listening                    |

---

## 🖼️ Dashboard & UI Overview

AKASH AI includes **two graphical interfaces** in the repository:

| Interface                         | File                      | Visual Style & Implemented Controls                                                                                                                                                                                                                                               |
| :-------------------------------- | :------------------------ | :-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **React + Tauri Command Center**  | `akash-ai-ui/src/App.tsx` | Dark cyber HUD (`Orbitron` & `Inter` fonts), animated pulsing cyan orb visualizer (`orb-container`), live status badge (`SYSTEM READY` / `LISTENING` / `CONNECTION ERROR`), and `ACTIVATE AKASH AI` / `STOP LISTENING` toggle button connected to FastAPI (`127.0.0.1:8000`).     |
| **Python Cyber Intelligence GUI** | `frontend.py`             | CustomTkinter dark command center (`1380x850`) with animated geometric canvas core, real-time clock, quick-access sidebar buttons (`CURRENT TIME`, `TODAY'S DATE`, `ASK THE AI`, `CLEAR SESSION`), live conversation pane, system log console, text entry dock, and `MIC` button. |

> [!TIP]
> **Adding Screenshots:** Once you capture screenshots of the running React/Tauri dashboard and CustomTkinter Command Center (for example in a `docs/screenshots/` folder), you can embed them directly here using standard Markdown (`![Dashboard](docs/screenshots/dashboard.png)`).

---

## 📋 Installation Requirements

Before installing AKASH AI, make sure your system has:

- **Operating System:** Windows 10 or Windows 11 _(required for Windows `os.startfile` `shell:AppsFolder` WhatsApp Beta launch, `.exe` app shortcuts, `pywin32`, and SAPI5 tests)_
- **Python:** Python `3.10` or newer (`pip` included)
- **Ollama:** Installed locally with the `qwen3:8b` model pulled
- **Node.js & npm:** Node.js `18+` / `20+` (for the React + Vite frontend in `akash-ai-ui`)
- **Rust & Cargo _(Optional)_:** Required only if you want to run or bundle the native desktop wrapper via `tauri` (`akash-ai-ui/src-tauri`)
- **Hardware & Network:**
  - Working **microphone** and **speakers/headphones**
  - Active **internet connection** (used by `SpeechRecognition`'s Google Speech API and `edge-tts` neural synthesis; LLM inference itself runs locally via Ollama)

---

## 🚀 Step-by-Step Installation Guide

### 1️⃣ Clone the Repository

```powershell
git clone https://github.com/neeraj2002-gupta/Akash-AI-Voice-Assistant.git
cd Akash-AI-Voice-Assistant
```

_(If you opened the local workspace folder `Akash-AI` directly, run all root commands from that folder.)_

---

### 2️⃣ Python Environment Setup

Create and activate a Python virtual environment in the project root, then install the dependencies from `akash-ai-ui/requirements.txt` along with the Windows UI automation libraries imported in `main.py`:

```powershell
# Create virtual environment
python -m venv .venv

# Activate virtual environment (Windows PowerShell)
.\.venv\Scripts\Activate.ps1

# Upgrade pip
python -m pip install --upgrade pip

# Install project dependencies
pip install -r akash-ai-ui\requirements.txt

# Install desktop automation packages used by main.py (WhatsApp & window control)
pip install pyautogui pyperclip pygetwindow
```

> [!IMPORTANT]
> If PowerShell blocks script activation, run `Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned` once, or activate via Command Prompt using `.venv\Scripts\activate.bat`.

---

### 3️⃣ Ollama and AI Model Setup

AKASH AI connects to Ollama at `http://localhost:11434/api/generate` using the `qwen3:8b` model (`MODEL_NAME = "qwen3:8b"` in `main.py`).

1. Download and install **Ollama** from [ollama.com](https://ollama.com).
2. Pull the required model:

```powershell
ollama pull qwen3:8b
```

3. Verify that Ollama is running locally:

```powershell
ollama serve
```

_(On Windows, the Ollama desktop service usually runs automatically on port `11434` after installation.)_

---

### 4️⃣ Backend Setup

With your `.venv` activated and Ollama running, start the FastAPI backend from the project root:

```powershell
uvicorn api:app --reload --host 127.0.0.1 --port 8000
```

Verify the backend is online in your browser or terminal:

- Root check: `http://127.0.0.1:8000/` → `{"name":"AKASH AI","status":"online"}`
- Status check: `http://127.0.0.1:8000/api/status` → `{"ai_core":"online","voice_engine":"ready","model":"qwen3:8b"}`

---

### 5️⃣ Frontend Setup

Open a **second terminal**, navigate to the `akash-ai-ui` directory, install npm packages, and start the Vite development server:

```powershell
cd akash-ai-ui
npm install
npm run dev
```

The React dashboard will launch at **`http://localhost:5173`** (which matches the CORS allowlist configured in `api.py`).

#### Optional: Run or Build as a Native Tauri Desktop App

If you have the [Tauri prerequisites (Rust + C++ Build Tools + WebView2)](https://v2.tauri.app/start/prerequisites/) installed:

```powershell
cd akash-ai-ui
npx tauri dev      # Launch native desktop window in dev mode
npx tauri build    # Build production Windows installer/executable
```

---

## 📁 Project Folder Structure

```text
Akash-AI/
├── main.py                      # Core voice engine: Ollama LLM, streaming TTS, STT, app launcher & WhatsApp automation
├── api.py                       # FastAPI REST server (/api/status, /api/voice/start, /api/voice/stop)
├── frontend.py                  # Standalone CustomTkinter "Cyber Intelligence Command Center" desktop GUI
├── test_voice.py                # Diagnostic test for offline Windows SAPI5 TTS (pyttsx3)
├── test_edge_voice.py           # Diagnostic test for Microsoft Edge-TTS neural voice output
└── akash-ai-ui/                 # React + TypeScript + Vite + Tauri v2 frontend workspace
    ├── package.json             # Frontend & Tauri CLI dependencies and npm scripts
    ├── requirements.txt         # Pinned Python dependencies for backend & CustomTkinter UI
    ├── index.html               # Web app entry HTML
    ├── vite.config.ts           # Vite configuration
    ├── tsconfig.json            # TypeScript configuration
    ├── eslint.config.js         # ESLint configuration
    ├── public/                  # Static public assets (favicon.svg, icons.svg)
    ├── src/
    │   ├── App.tsx              # Command Center dashboard UI & FastAPI voice toggle logic
    │   ├── App.css              # Dark cyber UI styling & orb animations
    │   ├── index.css            # Global stylesheet
    │   └── main.tsx             # React DOM mount entry point
    └── src-tauri/               # Tauri v2 Rust desktop wrapper
        ├── Cargo.toml           # Rust dependencies (tauri 2.13.0, tauri-plugin-log)
        ├── tauri.conf.json      # Tauri window, build & bundle settings (com.akash.ai)
        ├── build.rs             # Tauri build script
        ├── capabilities/        # Tauri v2 permission capabilities
        ├── icons/               # Desktop application icons
        └── src/
            ├── main.rs          # Tauri binary entry point
            └── lib.rs           # Tauri app builder & logging plugin setup
```

---

## 🎮 Usage Instructions

You can run AKASH AI in **three different modes** depending on your preference:

### Mode 1: Web / Tauri Dashboard + FastAPI Backend (Recommended)

1. Ensure **Ollama** is running (`qwen3:8b` pulled).
2. Start the FastAPI backend in Terminal 1:
   ```powershell
   uvicorn api:app --reload --host 127.0.0.1 --port 8000
   ```
3. Start the React UI in Terminal 2:
   ```powershell
   cd akash-ai-ui
   npm run dev
   ```
4. Open `http://localhost:5173` and click **`ACTIVATE AKASH AI`** to start voice listening, or **`STOP LISTENING`** to pause it.

### Mode 2: Standalone Python Desktop GUI (`frontend.py`)

Run the CustomTkinter interface directly without Node.js or FastAPI:

```powershell
python frontend.py
```

- Type a command in the input bar and press **Enter** (or click **`TRANSMIT ➤`**).
- Click **`◉ MIC`** to speak a voice command.
- Use sidebar buttons for **Current Time**, **Today's Date**, or **Clear Session**.

### Mode 3: Terminal Voice & Text CLI (`main.py`)

Run the lightweight console assistant:

```powershell
python main.py
```

- Press **Enter** on an empty prompt to speak into your microphone (7-second capture window).
- Or type a command directly and press **Enter**.
- Type `exit`, `quit`, or `bye` to close the assistant.

### Mode 4: Voice Engine Diagnostics

```powershell
python test_voice.py        # Test offline Windows SAPI5 voices via pyttsx3
python test_edge_voice.py   # Test Edge-TTS neural voice synthesis & playsound playback
```

### 💬 Example Commands

| Category               | Example Spoken / Typed Command                                                                             | Behavior                                                                                                               |
| :--------------------- | :--------------------------------------------------------------------------------------------------------- | :--------------------------------------------------------------------------------------------------------------------- |
| **General AI Q&A**     | _"Explain how FastAPI works in simple words"_                                                              | Streams `qwen3:8b` answer and speaks sentence-by-sentence                                                              |
| **Time & Date**        | _"What time is it?"_ / _"What is today's date?"_ / _"What day is it?"_                                     | Responds immediately using local system time                                                                           |
| **Open Apps**          | _"Open Google Chrome"_, _"Launch VS Code"_, _"Open Calculator"_, _"Start Notepad"_, _"Open File Explorer"_ | Launches the requested Windows application                                                                             |
| **WhatsApp Beta**      | _"Open WhatsApp and send message to Rahul hello bro"_                                                      | Opens WhatsApp Beta, searches contact, drafts message, and asks _"Should I send it? Say yes to send or no to cancel."_ |
| **Multi-Word Contact** | _"Send WhatsApp message to Rahul Sharma saying I will call you soon"_                                      | Uses `saying` (or `:`) to separate multi-word contact names                                                            |
| **Stop / Exit**        | _"Exit"_, _"Quit"_, _"Bye"_, _"Stop listening"_                                                            | Speaks goodbye and stops the listening loop                                                                            |

---

## 🔒 Security Notes

- **Local LLM Processing:** All AI prompts and responses stay on your machine between Python and Ollama (`http://localhost:11434`).
- **Restricted Local CORS:** `api.py` limits browser access to `http://localhost:5173` and `http://127.0.0.1:5173`.
- **No Hardcoded Secrets:** The repository contains no hardcoded API keys, tokens, or external credentials.
- **Human-in-the-Loop Automation Safeguards:**
  - WhatsApp automation **never sends a message automatically**—it drafts the text and requires explicit voice confirmation (`"yes"` vs. `"no"`) before pressing Enter.
  - `pyautogui.FAILSAFE = True` is enabled in `main.py`, allowing instant abort by moving the mouse cursor to the top-left corner of the screen.
- **Online Speech Services Notice:** While LLM inference is 100% local, voice input (`SpeechRecognition` via `recognize_google`) and neural TTS (`edge-tts`) communicate with Google and Microsoft speech endpoints over HTTPS.
- **Local Artifacts & Logs:** Avoid committing `.venv/`, `node_modules/`, `dist/`, `src-tauri/target/`, `akash_ai.log`, or generated `.mp3` test files to version control.

---

## 🗺️ Future Roadmap

Since AKASH AI is actively under development, planned improvements include:

- [ ] **Unified Requirements:** Add `pyautogui`, `pyperclip`, and `pygetwindow` directly into a root `requirements.txt` for single-command installation.
- [ ] **Real-Time WebSocket / SSE Streaming to React UI:** Stream live user transcripts, AI responses, and system logs directly into `akash-ai-ui` instead of status-only polling.
- [ ] **GUI Feature Parity:** Connect `frontend.py` to `ask_and_speak_streaming()` and `open_application()` so the CustomTkinter GUI shares the full CLI/API streaming pipeline.
- [ ] **Hands-Free Wake Word Detection:** Add configurable wake-word activation (e.g., _"Hey Akash"_) instead of fixed 7-second listening intervals.
- [ ] **Fully Offline STT/TTS Mode:** Add optional local Whisper STT and `pyttsx3` fallback for 100% offline operation without internet access.
- [ ] **Dynamic Settings Panel:** Allow switching Ollama models, TTS voices, and recording durations from the UI or `.env` configuration.

---

## 🤝 Contribution Guidelines

Contributions, bug reports, and feature ideas are welcome!

1. **Fork** the repository.
2. **Create** a new feature branch:
   ```powershell
   git checkout -b feature/your-feature-name
   ```
3. **Commit** your changes with clear, descriptive messages.
4. **Push** to your fork and open a **Pull Request** describing what was changed and tested.

---

## 👨‍💻 About the Author

<div align="center">

### **Neeraj Gupta**

_Python Developer & AI Enthusiast building local-first voice assistants, full-stack Python/React tools, and intelligent desktop automation._

<p>
  <a href="https://github.com/neeraj2002-gupta">
    <img src="https://img.shields.io/badge/GitHub-neeraj2002--gupta-181717?style=for-the-badge&logo=github&logoColor=white" alt="GitHub Profile" />
  </a>
</p>

</div>

---

## 🔗 GitHub Profile Link

- **Author GitHub Profile:** [https://github.com/neeraj2002-gupta](https://github.com/neeraj2002-gupta)
- **Project Repository:** [https://github.com/neeraj2002-gupta/Akash-AI-Voice-Assistant](https://github.com/neeraj2002-gupta/Akash-AI-Voice-Assistant)

---

## ⭐ Star the Repository

<div align="center">

If you find **AKASH AI** helpful, interesting, or inspiring for your own local AI voice assistant journey, please consider giving the repository a **Star**! ⭐

<a href="https://github.com/neeraj2002-gupta/Akash-AI-Voice-Assistant">
  <img src="https://img.shields.io/badge/⭐%20Star%20This%20Repository-Akash--AI--Voice--Assistant-FFD700?style=for-the-badge&logo=github&logoColor=black" alt="Star Akash AI Repository" />
</a>

<br /><br />

<sub>Made with ❤️ in Python by <a href="https://github.com/neeraj2002-gupta">Neeraj Gupta</a></sub>

</div>
