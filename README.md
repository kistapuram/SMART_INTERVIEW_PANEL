# AI Interview Panel

![python](https://img.shields.io/badge/python-3.11-3776AB?style=flat-square&logo=python&logoColor=white) ![streamlit](https://img.shields.io/badge/streamlit-app-FF4B4B?style=flat-square&logo=streamlit&logoColor=white) ![Groq](https://img.shields.io/badge/Groq-LLM-F55036?style=flat-square&logo=&logoColor=white) ![Whisper](https://img.shields.io/badge/Whisper-speech to text-412991?style=flat-square&logo=&logoColor=white)

A Streamlit app that simulates a real interview. Enter a job role, optionally upload your resume, and a panel of AI interviewers asks you ten questions. Answer by typing or by speaking, and get instant feedback with scores.

## How it works

1. **Questions.** You enter a role (and optionally a PDF resume). A language model (`llama-3.1-8b-instant` on Groq) writes **10 questions: 3 HR, 4 technical and 3 manager**, tailored to the resume when one is uploaded.
2. **Answers.** Type your answer, or record it: speech is transcribed with `whisper-large-v3`.
3. **Feedback.** Each answer is evaluated and scored out of 10 for **confidence, technical depth and communication**, with written feedback.
4. **Summary.** After the last question you see your totals and an overall progress bar.

## Run it locally

You need a Groq API key from <https://console.groq.com>.

```bash
git clone https://github.com/kistapuram/SMART_INTERVIEW_PANEL.git
cd SMART_INTERVIEW_PANEL
pip install -r requirements.txt
echo GROQ_API_KEY=your-key-here > .env
streamlit run app.py
```

The key is read from the environment (`.env` is git-ignored), so it never needs to be written in the code.

## Files

| File | Purpose |
|---|---|
| `app.py` | The Streamlit interface and interview flow |
| `utils.py` | Resume text extraction (PyPDF2), question generation, answer evaluation, score parsing and speech transcription |
| `.devcontainer/` | A Python 3.11 development container |

## Good to know

Scores come from a language model, so they are guidance for practice, not an objective rating, and they can vary from one run to the next.
