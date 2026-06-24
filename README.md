# 🎓 Live Lecture Note-Taker

A real-time AI system that listens to a lecture through your microphone, transcribes speech live, and generates structured notes and a knowledge graph as the lecture happens — not after.

## ✨ Features
- **Real-time speech-to-text** using Groq Whisper (no waiting, no uploading files afterward)
- **Live AI note generation** — structured bullet-point notes appear as the lecture progresses
- **Automatic concept detection** — key terms are flagged and tagged live
- **Dynamic knowledge graph** — visually connects concepts as they're introduced
- **Final study guide generation** — clean, organized summary with headers, key points, and definitions at the end of the session
- Downloadable study guide as a text file
- Dark themed, distraction-free UI

## 🤖 How It Works

```
🎙️ Microphone ──▶ 5-second audio chunks ──▶ Groq Whisper (transcription)
                                                      │
                                                      ▼
                                        LLaMA 3.3 70B (note generation)
                                                      │
                              ┌───────────────────────┴───────────────────────┐
                              ▼                                               ▼
                      Live structured notes                      Concept detection + graph update
```

Each 5-second chunk of speech is transcribed and immediately analyzed by the LLM, which decides whether it contains new information worth noting and whether it introduces a key concept. This creates a genuinely real-time, incremental note-taking experience rather than a single end-of-lecture summary.

## 🛠️ Tech Stack
| Tool | Purpose |
|---|---|
| Groq Whisper (whisper-large-v3-turbo) | Real-time speech-to-text |
| Groq API (LLaMA 3.3 70B) | Incremental note generation & final summary |
| sounddevice | Live microphone audio capture |
| NetworkX + Plotly | Dynamic knowledge graph visualization |
| Streamlit | Real-time updating web UI |

## ⚙️ Run Locally

This project requires **microphone access**, so it must be run locally — it cannot be deployed to a standard cloud-hosted demo.

1. Clone the repo
   ```bash
   git clone https://github.com/HiraArif666/live-lecture-notes.git
   cd live-lecture-notes
   ```

2. Create virtual environment
   ```bash
   python -m venv venv
   venv\Scripts\activate
   ```

3. Install dependencies
   ```bash
   pip install -r requirements.txt
   ```

4. Add your Groq API key in a `.env` file
   ```
   GROQ_API_KEY=your_key_here
   ```

5. Run the app
   ```bash
   streamlit run app.py
   ```

## 📸 How to Use
1. Click **Start Recording**
2. Speak naturally, or play a lecture/video near your microphone
3. Watch notes and the knowledge graph build live, every 5 seconds
4. Click **Stop** when the lecture ends
5. Click **Generate Final Study Guide** for a clean, organized summary
6. Download the study guide as a text file

## 🔑 Get a Free Groq API Key
Visit [console.groq.com](https://console.groq.com) to get your free API key.

## ⚠️ Note
- Requires a working microphone and is intended to run locally (not deployed)
- Works best with clear, steady speech and minimal background noise
- This is a simulated real-time pipeline using 5-second polling chunks, not continuous streaming transcription — a deliberate, practical design choice that still delivers a genuinely live note-taking experience
- 
