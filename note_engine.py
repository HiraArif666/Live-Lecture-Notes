import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))


def transcribe_audio(audio_buffer):
    """Send audio chunk to Groq Whisper and get transcribed text"""
    try:
        transcription = client.audio.transcriptions.create(
            file=audio_buffer,
            model="whisper-large-v3-turbo",
            language="en",
            response_format="text"
        )
        return transcription.strip()
    except Exception as e:
        print(f"Transcription error: {e}")
        return ""


def generate_notes(new_text, running_context):
    """Generate structured notes incrementally based on new transcribed text"""

    prompt = f"""You are a live lecture note-taking assistant. You will receive small chunks 
of a lecture transcript as the lecture is happening in real time.

So far the lecture has covered (context):
{running_context if running_context else "Nothing yet, this is the beginning."}

New chunk just spoken:
"{new_text}"

Your job:
1. If this chunk contains NEW information, write 1-3 concise bullet point notes for it
2. If this chunk is filler, repetition, or unclear, return "SKIP"
3. Identify any KEY CONCEPT or TERM mentioned (just the term, or "NONE" if none)

Respond in this exact format:
NOTES: [your bullet points, or SKIP]
CONCEPT: [key term, or NONE]"""

    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=300,
            temperature=0.3
        )
        return response.choices[0].message.content
    except Exception as e:
        print(f"Note generation error: {e}")
        return "NOTES: SKIP\nCONCEPT: NONE"


def parse_response(response_text):
    """Parse the structured response into notes and concept"""
    notes_lines = []
    concept = "NONE"
    in_notes_section = False

    for line in response_text.split("\n"):
        stripped = line.strip()

        if stripped.startswith("NOTES:"):
            in_notes_section = True
            # Capture anything on the same line after NOTES:
            same_line = stripped.replace("NOTES:", "").strip()
            if same_line:
                notes_lines.append(same_line)
            continue

        if stripped.startswith("CONCEPT:"):
            in_notes_section = False
            concept = stripped.replace("CONCEPT:", "").strip()
            continue

        if in_notes_section and stripped:
            notes_lines.append(stripped)

    notes = "\n".join(notes_lines)
    return notes, concept


def generate_final_summary(full_transcript):
    """Generate a final clean summary at the end of the lecture"""
    prompt = f"""Here is a full lecture transcript. Create a well-organized study guide with:

1. **Lecture Title/Topic** (infer from content)
2. **Main Sections** with headers
3. **Key Points** under each section
4. **Important Definitions**
5. **Summary** (3-4 sentences)

Transcript:
{full_transcript[:10000]}"""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=1500
    )
    return response.choices[0].message.content