from groq import Groq
import os
from dotenv import load_dotenv
import re
import PyPDF2

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# ---------------- RESUME TEXT EXTRACTION ----------------
def extract_resume_text(file):
    reader = PyPDF2.PdfReader(file)
    text = ""

    for page in reader.pages:
        text += page.extract_text() or ""

    return text


# ---------------- GENERATE QUESTIONS ----------------
def generate_questions(role, resume_text=None):

    if resume_text:
        prompt = f"""
        You are a STRICT AI Interview Panel.

        Based on this resume:
        {resume_text}

        Generate EXACTLY 10 questions:
        - 3 HR
        - 4 Technical
        - 3 Manager

        Format:
        1. [HR] ...
        2. [HR] ...
        3. [HR] ...
        4. [Technical] ...
        5. [Technical] ...
        6. [Technical] ...
        7. [Technical] ...
        8. [Manager] ...
        9. [Manager] ...
        10. [Manager] ...
        """
    else:
        prompt = f"""
        You are a STRICT AI Interview Panel .

        Generate EXACTLY 10 questions for {role}:

        - 3 HR
        - 4 Technical
        - 3 Manager

        Format:
        1. [HR] ...
        2. [HR] ...
        3. [HR] ...
        4. [Technical] ...
        5. [Technical] ...
        6. [Technical] ...
        7. [Technical] ...
        8. [Manager] ...
        9. [Manager] ...
        10. [Manager] ...
        """

    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[{"role": "user", "content": prompt}]
    )

    text = response.choices[0].message.content

    # Clean list
    questions = [
        q.strip()
        for q in text.split("\n")
        if q.strip() and any(tag in q for tag in ["[HR]", "[Technical]", "[Manager]"])
    ]

    return questions


# ---------------- EVALUATE ANSWER ----------------
def evaluate_answer(answer):
    prompt = f"""
    You are a STRICT interviewer .

    Be critical. Be honest. No sugar-coating.

    Return STRICTLY:

    Confidence: X/10
    Technical: X/10
    Communication: X/10

    Strengths:
    - ...

    Weaknesses:
    - ...

    Improvement Tips:
    - ...

    Answer:
    {answer}
    """

    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[{"role": "user", "content": prompt}]
    )

    return response.choices[0].message.content


# ---------------- EXTRACT SCORES ----------------
def extract_scores(text):
    confidence = re.search(r"Confidence:\s*(\d+)", text)
    technical = re.search(r"Technical:\s*(\d+)", text)
    communication = re.search(r"Communication:\s*(\d+)", text)

    return {
        "confidence": int(confidence.group(1)) if confidence else 0,
        "technical": int(technical.group(1)) if technical else 0,
        "communication": int(communication.group(1)) if communication else 0
    }

def transcribe_audio(audio_bytes):
    import tempfile

    # Save audio temporarily
    with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as f:
        f.write(audio_bytes)
        temp_path = f.name

    # Transcribe using Groq Whisper
    with open(temp_path, "rb") as file:
        transcription = client.audio.transcriptions.create(
            file=file,
            model="whisper-large-v3"
        )

    return transcription.text