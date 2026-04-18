import streamlit as st
from utils import generate_questions, evaluate_answer, extract_scores, extract_resume_text, transcribe_audio
from streamlit_mic_recorder import mic_recorder

# ---------------- PAGE CONFIG ----------------
st.set_page_config(page_title="AI Interview Panel", layout="wide")

# ---------------- SESSION STATE ----------------
if "questions" not in st.session_state:
    st.session_state.questions = []

if "current_q" not in st.session_state:
    st.session_state.current_q = 0

if "scores" not in st.session_state:
    st.session_state.scores = []

if "started" not in st.session_state:
    st.session_state.started = False

if "voice_text" not in st.session_state:
    st.session_state.voice_text = ""

if "last_q" not in st.session_state:
    st.session_state.last_q = -1

# ---------------- PREMIUM CSS ----------------
st.markdown("""
<style>

/* BACKGROUND */
[data-testid="stAppViewContainer"] {
    background: linear-gradient(135deg, #0f2027, #203a43, #2c5364);
    color: white;
}

/* REMOVE EXTRA LINES */
hr {border: none;}

/* SPACING */
.block-container {padding-top: 2rem;}

/* CARD */
.card {
    background: rgba(255,255,255,0.08);
    padding: 25px;
    border-radius: 18px;
    backdrop-filter: blur(12px);
    box-shadow: 0 8px 32px rgba(0,0,0,0.3);
    margin-bottom: 25px;
    transition: 0.3s;
}

.card:hover {
    transform: scale(1.01);
}

/* BUTTON */
.stButton>button {
    background: linear-gradient(45deg, #ff416c, #ff4b2b);
    color: white;
    border-radius: 12px;
    height: 50px;
    font-size: 16px;
    border: none;
}

/* TEXT AREA */
textarea {
    border-radius: 12px !important;
    background-color: #0f172a !important;
    color: white !important;
}

/* METRICS */
[data-testid="metric-container"] {
    background: rgba(255,255,255,0.08);
    padding: 20px;
    border-radius: 15px;
}

/* PROGRESS */
.stProgress > div > div > div {
    background: linear-gradient(to right, #00c6ff, #0072ff);
}

/* TITLE */
h1 {
    text-align: center;
    font-size: 42px;
}

</style>
""", unsafe_allow_html=True)

# ---------------- HEADER ----------------
st.markdown("""
<h1>🤖 AI Interview Panel 😈</h1>
<p style='text-align:center; opacity:0.7;'>
🚀 Smart AI Interview | Voice + Resume | Strict Mode
</p>
""", unsafe_allow_html=True)

# ---------------- INPUT CARD ----------------
st.markdown("<div class='card'>", unsafe_allow_html=True)

role = st.text_input("💼 Enter Job Role", "Python Developer")

uploaded_file = st.file_uploader("📄 Upload Resume (optional)", type=["pdf"])

resume_text = None
if uploaded_file:
    resume_text = extract_resume_text(uploaded_file)
    st.success("✅ Resume uploaded")

if st.button("🚀 Start Interview"):
    st.session_state.questions = generate_questions(role, resume_text)
    st.session_state.current_q = 0
    st.session_state.scores = []
    st.session_state.started = True
    st.session_state.voice_text = ""

st.markdown("</div>", unsafe_allow_html=True)

# ---------------- INTERVIEW FLOW ----------------
if st.session_state.started:

    current = st.session_state.current_q
    total = len(st.session_state.questions)

    # Reset voice for new question
    if st.session_state.last_q != current:
        st.session_state.voice_text = ""
        st.session_state.last_q = current

    if current < total:

        question = st.session_state.questions[current]

        # Progress bar
        progress = (current + 1) / total
        st.progress(progress)

        st.markdown(f"""
        <div style='text-align:center; margin-bottom:10px;'>
        Question {current+1} of {total}
        </div>
        """, unsafe_allow_html=True)

        # Agent card
        if "[HR]" in question:
            agent = "👩‍💼 HR Interviewer"
        elif "[Technical]" in question:
            agent = "👨‍💻 Technical Interviewer"
        else:
            agent = "👨‍💼 Manager"

        st.markdown(f"""
        <div class='card'>
        <h3>{agent}</h3>
        <h4>❓ {question}</h4>
        </div>
        """, unsafe_allow_html=True)

        # Voice input
        st.markdown("### 🎤 Speak your answer")
        audio = mic_recorder(start_prompt="🎤 Start Recording", stop_prompt="⏹ Stop")

        if audio:
            st.audio(audio["bytes"])

            with st.spinner("🧠 Transcribing..."):
                text = transcribe_audio(audio["bytes"])

            st.success(f"🗣 You said: {text}")
            st.session_state.voice_text = text

        # Answer input
        user_input = st.text_area(
            "✍️ Your Answer",
            value=st.session_state.voice_text,
            key="answer_box"
        )

        # Submit
        if st.button("Submit Answer"):

            if not user_input.strip():
                st.warning("⚠️ Enter answer first")
            else:
                with st.spinner("Evaluating..."):
                    feedback = evaluate_answer(user_input)

                st.markdown("<div class='card'>", unsafe_allow_html=True)
                st.markdown("### 🤖 Feedback")
                st.write(feedback)
                st.markdown("</div>", unsafe_allow_html=True)

                scores = extract_scores(feedback)
                st.session_state.scores.append(scores)

                st.session_state.current_q += 1
                st.session_state.voice_text = ""
                st.rerun()

    else:
        st.success("🎉 Interview Completed!")

        total_conf = sum(s["confidence"] for s in st.session_state.scores)
        total_tech = sum(s["technical"] for s in st.session_state.scores)
        total_comm = sum(s["communication"] for s in st.session_state.scores)

        count = len(st.session_state.scores)

        st.markdown("<div class='card'>", unsafe_allow_html=True)
        st.markdown("<h2 style='text-align:center;'>📊 Final Performance</h2>", unsafe_allow_html=True)

        col1, col2, col3 = st.columns(3)
        col1.metric("Confidence", f"{total_conf//count}/10")
        col2.metric("Technical", f"{total_tech//count}/10")
        col3.metric("Communication", f"{total_comm//count}/10")

        st.progress((total_conf + total_tech + total_comm) / (count * 30))

        if st.button("🔄 Restart"):
            st.session_state.started = False
            st.session_state.questions = []
            st.session_state.scores = []
            st.session_state.current_q = 0
            st.session_state.voice_text = ""
            st.rerun()

        st.markdown("</div>", unsafe_allow_html=True)