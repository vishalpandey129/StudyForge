import streamlit as st
from google import genai
import os
from datetime import datetime
from dotenv import load_dotenv
from PyPDF2 import PdfReader
from PIL import Image
import pytesseract
import time
import json
import re

# ---------------- SETUP ----------------
load_dotenv()
api_key = os.getenv("GOOGLE_API_KEY")

st.set_page_config(page_title="StudyForge | AI Study Assistant", page_icon="📘", layout="wide")

# ---------------- PREMIUM CSS ----------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Sora:wght@600;700;800&family=Inter:wght@400;500;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background: linear-gradient(160deg, #0F0C29 0%, #24243e 45%, #1a1a3d 100%);
}

.hero-wrap {
    background: linear-gradient(135deg, rgba(124,58,237,0.25) 0%, rgba(56,189,248,0.18) 100%);
    border: 1px solid rgba(255,255,255,0.12);
    backdrop-filter: blur(12px);
    border-radius: 20px;
    padding: 2.2rem 2.5rem;
    margin-bottom: 1.8rem;
    box-shadow: 0 8px 32px rgba(124,58,237,0.15);
}
.hero-title {
    font-family: 'Sora', sans-serif;
    font-size: 2.5rem;
    font-weight: 800;
    background: linear-gradient(90deg, #A78BFA 0%, #38BDF8 60%, #34D399 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin: 0;
    letter-spacing: -0.5px;
}
.hero-sub {
    color: #CBD5E1;
    font-size: 1.02rem;
    font-weight: 500;
    margin-top: 0.5rem;
}

h2, h3, label, p, span, div {
    color: #E2E8F0;
}

div[data-testid="stTabs"] button {
    font-weight: 600;
    font-size: 0.95rem;
    color: #94A3B8;
}
div[data-testid="stTabs"] button[aria-selected="true"] {
    color: #38BDF8;
    border-bottom: 3px solid #38BDF8;
}

div[data-testid="stExpander"] {
    border-radius: 14px;
    border: 1px solid rgba(255,255,255,0.1);
    background: rgba(255,255,255,0.04);
    backdrop-filter: blur(8px);
}

.stTextArea textarea, .stTextInput input {
    background-color: rgba(255,255,255,0.06) !important;
    color: #E2E8F0 !important;
    border: 1px solid rgba(255,255,255,0.12) !important;
    border-radius: 10px !important;
}

.stChatMessage {
    border-radius: 14px;
    background: rgba(255,255,255,0.05) !important;
    border: 1px solid rgba(255,255,255,0.08);
}

.stButton button {
    border-radius: 9px;
    font-weight: 600;
    border: none;
    background: rgba(255,255,255,0.08);
    color: #E2E8F0;
}
.stButton button[kind="primary"] {
    background: linear-gradient(90deg, #7C3AED 0%, #38BDF8 100%);
    color: #FFFFFF;
}
.stButton button[kind="primary"]:hover {
    background: linear-gradient(90deg, #8B5CF6 0%, #4FC3F7 100%);
}

.stDownloadButton button {
    border-radius: 9px;
    font-weight: 600;
    background: linear-gradient(90deg, #34D399 0%, #38BDF8 100%);
    color: #0F0C29;
    border: none;
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #1a1a3d 0%, #0F0C29 100%);
    border-right: 1px solid rgba(255,255,255,0.08);
}
[data-testid="stSidebar"] * {
    color: #E2E8F0 !important;
}

.flashcard-def {
    color: #CBD5E1;
    font-size: 0.95rem;
}

.stat-box {
    background: rgba(124,58,237,0.12);
    border: 1px solid rgba(124,58,237,0.25);
    border-radius: 12px;
    padding: 0.9rem 1.1rem;
    margin-bottom: 0.7rem;
}

div[data-baseweb="select"] > div {
    background-color: rgba(255,255,255,0.06) !important;
    border-color: rgba(255,255,255,0.12) !important;
}

/* Force dark background on ALL container/expander bodies */
div[data-testid="stExpander"] details,
div[data-testid="stExpander"] summary,
div[data-testid="stExpanderDetails"],
div[data-testid="stVerticalBlock"] > div {
    background-color: transparent !important;
}
div[data-testid="stExpander"] {
    background: rgba(255,255,255,0.04) !important;
}
div[data-testid="stExpander"] * {
    color: #E2E8F0 !important;
}

/* Chat input bar */
div[data-testid="stChatInput"] {
    background: rgba(255,255,255,0.06) !important;
    border: 1px solid rgba(255,255,255,0.15) !important;
    border-radius: 12px !important;
}
div[data-testid="stChatInput"] textarea {
    background: transparent !important;
    color: #E2E8F0 !important;
}
div[data-testid="stChatInput"] button {
    background: linear-gradient(90deg, #7C3AED, #38BDF8) !important;
}

/* Radio buttons */
div[data-testid="stRadio"] label, div[data-testid="stRadio"] p {
    color: #E2E8F0 !important;
}

/* Style vertical quiz radio options as separated, clickable option cards */
div[data-testid="stRadio"] div[role="radiogroup"]:not([data-testid="stRadioGroupHorizontal"]) > label {
    background: rgba(255, 255, 255, 0.05);
    border: 1px solid rgba(255, 255, 255, 0.12);
    border-radius: 11px;
    padding: 0.75rem 1.15rem;
    margin-bottom: 0.65rem;
    transition: all 0.2s ease;
    cursor: pointer;
    display: flex;
    align-items: center;
    width: 100%;
}
div[data-testid="stRadio"] div[role="radiogroup"]:not([data-testid="stRadioGroupHorizontal"]) > label:hover {
    background: rgba(124, 58, 237, 0.22);
    border-color: rgba(56, 189, 248, 0.45);
    transform: translateX(4px);
}

/* File uploader */
div[data-testid="stFileUploaderDropzone"] {
    background: rgba(255,255,255,0.05) !important;
    border: 1px dashed rgba(255,255,255,0.2) !important;
}
div[data-testid="stFileUploaderDropzone"] * {
    color: #CBD5E1 !important;
}

/* Number input, sliders */
div[data-testid="stNumberInput"] input {
    background: rgba(255,255,255,0.06) !important;
    color: #E2E8F0 !important;
    border-color: rgba(255,255,255,0.12) !important;
}
div[data-testid="stSlider"] label {
    color: #E2E8F0 !important;
}

/* Selectbox dropdown menu (popover) */
ul[role="listbox"], div[data-baseweb="popover"] {
    background-color: #1a1a3d !important;
}
li[role="option"] {
    background-color: #1a1a3d !important;
    color: #E2E8F0 !important;
}
li[role="option"]:hover {
    background-color: rgba(124,58,237,0.3) !important;
}
div[data-baseweb="select"] span {
    color: #E2E8F0 !important;
}

/* Main block container - kill default white */
[data-testid="stAppViewContainer"], [data-testid="stHeader"] {
    background: transparent !important;
}

/* Animated gradient background */
.stApp {
    background-size: 200% 200%;
    animation: gradientShift 15s ease infinite;
}
@keyframes gradientShift {
    0% { background-position: 0% 50%; }
    50% { background-position: 100% 50%; }
    100% { background-position: 0% 50%; }
}

/* Hero fade-in + glow pulse */
.hero-wrap {
    animation: fadeInDown 0.8s ease-out, glowPulse 4s ease-in-out infinite;
}
@keyframes fadeInDown {
    from { opacity: 0; transform: translateY(-15px); }
    to { opacity: 1; transform: translateY(0); }
}
@keyframes glowPulse {
    0%, 100% { box-shadow: 0 8px 32px rgba(124,58,237,0.15); }
    50% { box-shadow: 0 8px 40px rgba(56,189,248,0.25); }
}

/* Stat boxes hover lift */
.stat-box {
    transition: transform 0.2s ease, background 0.2s ease;
}
.stat-box:hover {
    transform: translateX(3px);
    background: rgba(124,58,237,0.2);
}

/* Buttons subtle scale on hover */
.stButton button, .stDownloadButton button {
    transition: transform 0.15s ease, box-shadow 0.15s ease;
}
.stButton button:hover, .stDownloadButton button:hover {
    transform: scale(1.02);
    box-shadow: 0 4px 14px rgba(124,58,237,0.35);
}
</style>
""", unsafe_allow_html=True)

if not api_key:
    st.error("⚠️ No API key found. Please add GOOGLE_API_KEY in your .env file.")
    st.stop()

client = genai.Client(api_key=api_key)

SUPPORTED_MODELS = ["gemini-3.8-flash", "gemini-3.5-flash", "gemini-3.5-flash-lite"]

def call_gemini(prompt, active_model=None):
    """Send a prompt to Gemini with exponential backoff and automatic model fallback for 503/high-demand and 404 errors."""
    chosen_model = active_model or st.session_state.get("selected_model", "gemini-3.8-flash")
    if chosen_model not in SUPPORTED_MODELS:
        chosen_model = "gemini-3.8-flash"

    # Try chosen model first, then fallback models if overloaded or unavailable
    models_to_try = [chosen_model] + [m for m in SUPPORTED_MODELS if m != chosen_model]

    last_error = ""
    for model_name in models_to_try:
        max_retries = 2
        for attempt in range(max_retries):
            try:
                response = client.models.generate_content(
                    model=model_name,
                    contents=prompt
                )
                if response and response.text:
                    return response.text
                return "⚠️ Received an empty response from Gemini."
            except Exception as e:
                error_message = str(e)
                last_error = error_message

                # 404 / NOT_FOUND / deprecated model: do not retry this model, switch immediately
                if "404" in error_message or "NOT_FOUND" in error_message or "no longer available" in error_message:
                    break

                # 503 / UNAVAILABLE / high demand: retry briefly, then try next model
                elif "503" in error_message or "UNAVAILABLE" in error_message or "high demand" in error_message.lower():
                    if attempt < max_retries - 1:
                        time.sleep(2)
                        continue
                    else:
                        break
                else:
                    # Non-retriable error (e.g. invalid key or blocked content)
                    return f"❌ Error: {error_message}"

    return (
        f"⚠️ Gemini is currently experiencing high demand. "
        "Please try again in a moment or switch models in the sidebar."
    )


def extract_text_from_upload(uploaded_file):
    """Extract text from an uploaded PDF or image file."""
    if uploaded_file is None:
        return ""
    try:
        if uploaded_file.type == "application/pdf":
            reader = PdfReader(uploaded_file)
            text = ""
            for page in reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
            if not text.strip():
                return "⚠️ Could not extract text — this PDF may be scanned/image-based. Try uploading it as an image instead."
            return text
        elif uploaded_file.type in ["image/png", "image/jpeg", "image/jpg"]:
            image = Image.open(uploaded_file)
            raw_text = pytesseract.image_to_string(image)
            if not raw_text.strip():
                return "⚠️ No text detected in this image."
            # Clean up OCR errors using Gemini (OCR often misreads letters)
            cleanup_prompt = f"""The following text was extracted from an image using OCR and may contain
misread words, broken spacing, or spelling errors (e.g. "LGDRITHMS" instead of "Algorithms").

RAW OCR TEXT:
\"\"\"
{raw_text}
\"\"\"

Fix obvious OCR errors (misread letters, merged/split words, spacing issues) and return ONLY the
corrected text. Do not summarize, explain, or add anything — just return the cleaned version of
the same content. If a word is ambiguous, use context to infer the most likely correct word."""
            try:
                cleaned = call_gemini(cleanup_prompt)
                if cleaned.startswith("⚠️") or cleaned.startswith("❌"):
                    return raw_text
                return cleaned
            except Exception:
                return raw_text  # fallback to raw OCR text if cleanup fails
        else:
            return "⚠️ Unsupported file type."
    except Exception as e:
        return f"⚠️ Error reading file: {str(e)}"


def notes_input_block(key_prefix):
    """Reusable block: paste text OR upload PDF/image, returns the combined notes text."""
    input_mode = st.radio(
        "How do you want to provide notes?",
        ["✍️ Paste text", "📄 Upload PDF/Image"],
        horizontal=True,
        key=f"{key_prefix}_mode"
    )
    notes_text = ""
    if input_mode == "✍️ Paste text":
        notes_text = st.text_area("Notes:", height=150, key=f"{key_prefix}_paste",
                                    label_visibility="collapsed", placeholder="Paste your study notes here...")
    else:
        uploaded = st.file_uploader("Upload a PDF or image", type=["pdf", "png", "jpg", "jpeg"],
                                      key=f"{key_prefix}_upload")
        if uploaded:
            with st.spinner("Extracting text..."):
                notes_text = extract_text_from_upload(uploaded)
            with st.expander("📋 Extracted text (preview)"):
                st.text(notes_text[:2000] + ("..." if len(notes_text) > 2000 else ""))
    return notes_text


def parse_quiz_response(raw_text):
    """Parse Gemini's quiz response into structured question dictionaries, supporting both JSON and text formats."""
    text = raw_text.strip()
    if text.startswith("```"):
        lines = text.splitlines()
        if lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].startswith("```"):
            lines = lines[:-1]
        text = "\n".join(lines).strip()

    # 1. Try direct JSON parsing
    try:
        data = json.loads(text)
        if isinstance(data, list) and len(data) > 0 and "question" in data[0]:
            return data
    except Exception:
        pass

    # 2. Try regex extraction of JSON array [ { ... } ]
    match = re.search(r"\[\s*\{.*\}\s*\]", text, re.DOTALL)
    if match:
        try:
            data = json.loads(match.group(0))
            if isinstance(data, list) and len(data) > 0 and "question" in data[0]:
                return data
        except Exception:
            pass

    # 3. Fallback: Parse line-by-line formatted text
    questions = []
    q_blocks = re.split(r"\n(?=(?:\*\*Q|\bQ)\d+[\.:])", text)
    for block in q_blocks:
        b_text = block.strip()
        if not b_text:
            continue
        lines = [l.strip() for l in b_text.splitlines() if l.strip()]
        if not lines:
            continue
        q_line = lines[0]
        diff = "Medium"
        if "🟢" in q_line or "easy" in q_line.lower():
            diff = "Easy"
        elif "🔴" in q_line or "hard" in q_line.lower():
            diff = "Hard"

        options = []
        ans = ""
        exp = ""
        for line in lines[1:]:
            if re.match(r"^[A-D][\)\.]\s*", line):
                options.append(line)
            elif "answer:" in line.lower():
                parts = line.split(":", 1)[1].strip()
                if "—" in parts or "-" in parts:
                    split_char = "—" if "—" in parts else "-"
                    ans = parts.split(split_char, 1)[0].strip()
                    exp = parts.split(split_char, 1)[1].strip()
                else:
                    ans = parts

        ans_letter = ""
        if ans:
            letter_match = re.search(r"[A-D]", ans)
            if letter_match:
                ans_letter = letter_match.group(0)
            else:
                ans_letter = ans

        questions.append({
            "number": len(questions) + 1,
            "difficulty": diff,
            "type": "MCQ" if options else "Short Answer",
            "question": re.sub(r"^\*{0,2}Q\d+[\.:]\s*(\[.*?\])?\s*", "", q_line).strip("* "),
            "options": options,
            "correct_answer": ans_letter,
            "explanation": exp or "Refer to your study notes."
        })
    return questions


def is_quiz_option_correct(selected_option, correct_ans, options):
    """Check if the user's selected option is correct."""
    if not selected_option:
        return False
    sel_clean = selected_option.strip()
    sel_letter = sel_clean[0].upper() if len(sel_clean) >= 2 and sel_clean[1] in [")", ".", ":"] else None

    corr_clean = str(correct_ans).strip()
    corr_letter = corr_clean[0].upper() if len(corr_clean) >= 2 and corr_clean[1] in [")", ".", ":"] else (corr_clean[0].upper() if len(corr_clean) == 1 else None)

    if sel_letter and corr_letter:
        return sel_letter == corr_letter
    if sel_letter and corr_clean.upper() == sel_letter:
        return True
    sel_text = sel_clean[2:].strip().lower() if sel_letter else sel_clean.lower()
    corr_text = corr_clean[2:].strip().lower() if corr_letter and len(corr_clean) > 2 else corr_clean.lower()
    return sel_text == corr_text or corr_text in sel_text or sel_text in corr_text


def get_correct_option_text(correct_ans, options):
    """Retrieve full text of the correct option."""
    if not options:
        return str(correct_ans)
    corr_clean = str(correct_ans).strip()
    letter = corr_clean[0].upper() if len(corr_clean) >= 1 and corr_clean[0].upper() in ["A", "B", "C", "D"] else None
    if letter:
        for opt in options:
            if opt.strip().upper().startswith(f"{letter})") or opt.strip().upper().startswith(f"{letter}."):
                return opt
    for opt in options:
        if corr_clean.lower() in opt.lower():
            return opt
    return str(correct_ans)


def format_quiz_for_download(questions):
    """Format structured questions into a clean downloadable study guide."""
    lines = ["📘 STUDYFORGE CUSTOM QUIZ", "=" * 45, ""]
    for q in questions:
        diff = q.get("difficulty", "Medium")
        lines.append(f"Q{q['number']}. [{diff}] {q['question']}")
        if q.get("options"):
            for opt in q["options"]:
                lines.append(f"   {opt}")
        lines.append("")

    lines.append("=" * 45)
    lines.append("ANSWER KEY & EXPLANATIONS:")
    lines.append("=" * 45)
    for q in questions:
        corr = q.get("correct_answer", "")
        corr_text = get_correct_option_text(corr, q.get("options", []))
        exp = q.get("explanation", "")
        lines.append(f"Q{q['number']}: {corr_text}")
        if exp:
            lines.append(f"   Explanation: {exp}")
        lines.append("")
    return "\n".join(lines)


# ---------------- SESSION STATE FOR PROGRESS ----------------
if "stats" not in st.session_state:
    st.session_state.stats = {"questions_asked": 0, "quizzes_made": 0, "summaries_made": 0, "flashcards_made": 0}

# ---------------- SIDEBAR: PROGRESS TRACKER & SETTINGS ----------------
with st.sidebar:
    st.markdown("### 📊 Your Study Session")
    st.markdown(f'<div class="stat-box">💬 Questions Asked<br><b style="font-size:1.4rem;">{st.session_state.stats["questions_asked"]}</b></div>', unsafe_allow_html=True)
    st.markdown(f'<div class="stat-box">📝 Quizzes Generated<br><b style="font-size:1.4rem;">{st.session_state.stats["quizzes_made"]}</b></div>', unsafe_allow_html=True)
    st.markdown(f'<div class="stat-box">📄 Summaries Made<br><b style="font-size:1.4rem;">{st.session_state.stats["summaries_made"]}</b></div>', unsafe_allow_html=True)
    st.markdown(f'<div class="stat-box">🗂️ Flashcard Sets<br><b style="font-size:1.4rem;">{st.session_state.stats["flashcards_made"]}</b></div>', unsafe_allow_html=True)
    st.markdown("---")
    st.markdown("### ⚙️ Model Selection")
    if st.session_state.get("selected_model") not in SUPPORTED_MODELS:
        st.session_state["selected_model"] = "gemini-3.8-flash"

    st.selectbox(
        "Active AI Model",
        SUPPORTED_MODELS,
        key="selected_model",
        help="If a model encounters high demand (503), StudyForge will automatically retry and fall back to alternative models."
    )
    st.markdown("---")
    st.caption(f"Session started: {datetime.now().strftime('%I:%M %p')}")

# ---------------- HERO HEADER ----------------
st.markdown("""
<div class="hero-wrap">
    <p class="hero-title">📘 StudyForge</p>
    <p class="hero-sub">AI-powered study companion — chat, quiz, summarize, and revise smarter.</p>
</div>
""", unsafe_allow_html=True)

tab1, tab2, tab3, tab4 = st.tabs(["💬 Ask Doubt", "📝 Quick Quiz", "📄 Summarize", "🗂️ Flashcards"])

# ======================================================
# TAB 1: ASK DOUBT
# ======================================================
with tab1:
    st.subheader("Chat About Your Notes")

    with st.expander("📋 Provide your notes (once, then chat freely)", expanded=True):
        notes_qa = notes_input_block("qa")

    explain_style = st.selectbox(
        "Answer style:",
        ["Simple & Friendly", "Exam-Focused", "Detailed & Technical"],
        key="explain_style"
    )

    if "qa_history" not in st.session_state:
        st.session_state.qa_history = []

    for msg in st.session_state.qa_history:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    user_question = st.chat_input("Ask a doubt about your notes...")

    if user_question:
        if not notes_qa.strip():
            st.warning("⚠️ Please provide your notes above first.")
        else:
            st.session_state.qa_history.append({"role": "user", "content": user_question})
            with st.chat_message("user"):
                st.markdown(user_question)

            history_text = ""
            for m in st.session_state.qa_history[-6:-1]:
                history_text += f"{m['role'].upper()}: {m['content']}\n"

            style_map = {
                "Simple & Friendly": "Explain like a friendly senior explaining to a junior — simple words, relatable examples.",
                "Exam-Focused": "Focus on exactly what would be asked in an exam — be precise, structured, and use terms examiners expect.",
                "Detailed & Technical": "Give an in-depth, technically thorough explanation with proper terminology."
            }

            with st.chat_message("assistant"):
                with st.spinner("Thinking..."):
                    prompt = f"""You are an expert tutor chatting with a student about their notes.

NOTES:
\"\"\"
{notes_qa}
\"\"\"

PREVIOUS CONVERSATION:
{history_text if history_text else "(first question)"}

STUDENT'S QUESTION: {user_question}

STYLE: {style_map[explain_style]}

Instructions:
1. Use ONLY the notes as source of truth. If insufficient, say so honestly.
2. Keep paragraphs short, use **bold** for key terms.
3. End with one line: "💡 Quick Recap" summarizing the key takeaway."""
                    answer = call_gemini(prompt)
                    if answer.startswith("⚠️") or answer.startswith("❌"):
                        st.error(answer)
                    else:
                        st.markdown(answer)
                        st.session_state.qa_history.append({"role": "assistant", "content": answer})
                        st.session_state.stats["questions_asked"] += 1

    if st.session_state.qa_history:
        if st.button("🗑️ Clear Chat", key="clear_qa"):
            st.session_state.qa_history = []
            st.rerun()

# ======================================================
# TAB 2: QUICK QUIZ
# ======================================================
with tab2:
    st.subheader("Generate an Interactive Quiz")

    with st.expander("📋 Provide your notes", expanded=True):
        notes_quiz = notes_input_block("quiz")

    st.markdown("**Customize your quiz:**")
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        easy_count = st.number_input("🟢 Easy", min_value=0, max_value=20, value=2, step=1)
    with col2:
        medium_count = st.number_input("🟡 Medium", min_value=0, max_value=20, value=2, step=1)
    with col3:
        hard_count = st.number_input("🔴 Hard", min_value=0, max_value=20, value=1, step=1)
    with col4:
        q_type = st.selectbox("Type", ["MCQ", "Short Answer", "Mixed"])

    total_q = easy_count + medium_count + hard_count
    st.caption(f"Total questions: **{total_q}**")

    if "quiz_questions" not in st.session_state:
        st.session_state.quiz_questions = []
    if "quiz_version" not in st.session_state:
        st.session_state.quiz_version = 0

    if st.button("🎯 Generate Quiz", key="btn_quiz", type="primary"):
        if not notes_quiz.strip():
            st.warning("⚠️ Please provide your notes first.")
        elif total_q == 0:
            st.warning("⚠️ Please select at least 1 question.")
        else:
            with st.spinner(f"Creating {total_q} interactive questions..."):
                format_instruction = {
                    "MCQ": "Each question must have exactly 4 options (A, B, C, D) with one correct answer.",
                    "Short Answer": "Each question needs a 1-2 sentence written answer (no options). Provide a model answer after each.",
                    "Mixed": "Mix MCQ (4 options) and Short Answer questions roughly evenly."
                }[q_type]

                prompt = f"""You are an experienced exam-setter creating a custom interactive quiz from study notes.

NOTES:
\"\"\"
{notes_quiz}
\"\"\"

Create a quiz with EXACTLY:
- {easy_count} EASY questions (basic recall/definitions)
- {medium_count} MEDIUM questions (understanding/application)
- {hard_count} HARD questions (analysis/comparison/critical thinking)

Question type: {q_type}. {format_instruction}

Return a valid JSON array of question objects. Every item in the JSON array must follow this exact schema:
[
  {{
    "number": 1,
    "difficulty": "Easy",
    "type": "MCQ",
    "question": "Question text here",
    "options": [
      "A) First option text",
      "B) Second option text",
      "C) Third option text",
      "D) Fourth option text"
    ],
    "correct_answer": "A",
    "explanation": "1-2 sentence explanation of why this answer is correct."
  }}
]

Important rules:
1. For MCQ, always provide exactly 4 options, each as a separate string starting with "A) ", "B) ", "C) ", "D) ".
2. "correct_answer" must be the uppercase letter ("A", "B", "C", or "D") matching the correct option.
3. For Short Answer, "options" must be [] and "correct_answer" should be the sample model answer.
4. Output ONLY the raw JSON array. Do not include markdown formatting or commentary."""

                quiz_raw = call_gemini(prompt)
                if quiz_raw.startswith("⚠️") or quiz_raw.startswith("❌"):
                    st.error(quiz_raw)
                else:
                    parsed = parse_quiz_response(quiz_raw)
                    if parsed:
                        st.session_state.quiz_questions = parsed
                        st.session_state.quiz_version += 1
                        st.session_state.stats["quizzes_made"] += 1
                        st.rerun()
                    else:
                        st.error("⚠️ Could not parse the generated quiz. Please try again.")

    if st.session_state.quiz_questions:
        st.markdown("---")
        total_mcqs = sum(1 for q in st.session_state.quiz_questions if q.get("type") == "MCQ")

        # Calculate live score
        answered_count = 0
        correct_count = 0
        for idx, q in enumerate(st.session_state.quiz_questions):
            if q.get("type") == "MCQ":
                sel = st.session_state.get(f"quiz_opt_{st.session_state.quiz_version}_{idx}")
                if sel is not None:
                    answered_count += 1
                    if is_quiz_option_correct(sel, q.get("correct_answer", ""), q.get("options", [])):
                        correct_count += 1

        if total_mcqs > 0:
            pct = int((correct_count / total_mcqs) * 100) if total_mcqs > 0 else 0
            st.markdown(f"""
            <div style="background: rgba(124,58,237,0.12); border: 1px solid rgba(124,58,237,0.3); border-radius: 14px; padding: 1rem 1.4rem; margin-bottom: 1.4rem; display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 10px;">
                <div>
                    <span style="font-weight: 700; color: #38BDF8; font-size: 1.05rem;">📊 Quiz Progress:</span>
                    <span style="color: #E2E8F0; margin-left: 8px;">Answered <b>{answered_count}</b> of <b>{total_mcqs}</b></span>
                </div>
                <div>
                    <span style="font-weight: 800; color: #34D399; font-size: 1.15rem;">Score: {correct_count} / {total_mcqs}</span>
                    <span style="color: #94A3B8; font-size: 0.95rem; margin-left: 6px;">({pct}%)</span>
                </div>
            </div>
            """, unsafe_allow_html=True)

        for idx, q in enumerate(st.session_state.quiz_questions):
            diff_icon = {"Easy": "🟢 Easy", "Medium": "🟡 Medium", "Hard": "🔴 Hard"}.get(q.get("difficulty", "Medium"), "🟡 Medium")

            st.markdown(f"#### Q{q.get('number', idx + 1)}. {diff_icon} &nbsp; {q.get('question', '')}")

            if q.get("type") == "MCQ" and q.get("options"):
                selected_choice = st.radio(
                    f"Options for Q{q.get('number', idx + 1)}",
                    options=q["options"],
                    index=None,
                    key=f"quiz_opt_{st.session_state.quiz_version}_{idx}",
                    label_visibility="collapsed"
                )

                if selected_choice:
                    is_right = is_quiz_option_correct(selected_choice, q.get("correct_answer", ""), q["options"])
                    correct_text = get_correct_option_text(q.get("correct_answer", ""), q["options"])
                    if is_right:
                        st.success(f"✅ **Correct!** &nbsp; {q.get('explanation', '')}")
                    else:
                        st.error(f"❌ **Incorrect.** The correct answer is **{correct_text}**.")
                        if q.get("explanation"):
                            st.info(f"💡 **Explanation:** {q.get('explanation')}")
            else:
                st.text_area(f"Your answer for Q{q.get('number', idx + 1)}:", key=f"sa_{st.session_state.quiz_version}_{idx}", placeholder="Write your answer here...")
                with st.expander("💡 Reveal Model Answer"):
                    st.markdown(f"**Model Answer:** {q.get('correct_answer', '')}")
                    if q.get("explanation"):
                        st.caption(f"Explanation: {q.get('explanation')}")

            st.markdown("<hr style='margin: 1.2rem 0; border: none; border-top: 1px solid rgba(255,255,255,0.08);'>", unsafe_allow_html=True)

        col_d1, col_d2, col_d3 = st.columns(3)
        with col_d1:
            download_data = format_quiz_for_download(st.session_state.quiz_questions)
            st.download_button("⬇️ Download Quiz & Answers", data=download_data, file_name="quiz.txt", mime="text/plain")
        with col_d2:
            if st.button("🔄 Reset Answers", key="btn_reset_quiz_answers"):
                st.session_state.quiz_version += 1
                st.rerun()
        with col_d3:
            if st.button("🗑️ Clear Quiz", key="btn_clear_quiz"):
                st.session_state.quiz_questions = []
                st.session_state.quiz_version += 1
                st.rerun()

        # Follow-up modification
        quiz_followup = st.chat_input("Ask to modify the quiz (e.g., 'make Q3 easier', 'add more questions')...", key="quiz_chat")
        if quiz_followup:
            with st.spinner("Updating quiz..."):
                prompt = f"""Current quiz questions:
{json.dumps(st.session_state.quiz_questions, indent=2)}

User's modification request: {quiz_followup}

Update the quiz according to the request and return the full updated quiz in the same JSON array format."""
                updated_raw = call_gemini(prompt)
                if updated_raw.startswith("⚠️") or updated_raw.startswith("❌"):
                    st.error(updated_raw)
                else:
                    updated_parsed = parse_quiz_response(updated_raw)
                    if updated_parsed:
                        st.session_state.quiz_questions = updated_parsed
                        st.session_state.quiz_version += 1
                        st.rerun()
                    else:
                        st.error("⚠️ Could not apply modifications to the quiz. Please try again.")

# ======================================================
# TAB 3: SUMMARIZE
# ======================================================
with tab3:
    st.subheader("Summarize & Refine")

    with st.expander("📋 Provide your notes", expanded=True):
        notes_summary = notes_input_block("summary")

    col1, col2 = st.columns(2)
    with col1:
        summary_length = st.select_slider("Summary length", options=["Very Short", "Short", "Medium", "Detailed"], value="Short")
    with col2:
        summary_style = st.selectbox("Style", ["Bullet Points", "Paragraph", "Table"])

    if "summary_history" not in st.session_state:
        st.session_state.summary_history = []

    for msg in st.session_state.summary_history:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    if st.button("✨ Summarize", key="btn_summary", type="primary"):
        if not notes_summary.strip():
            st.warning("⚠️ Please provide your notes first.")
        else:
            with st.spinner("Summarizing..."):
                length_map = {
                    "Very Short": "2-3 bullet points maximum",
                    "Short": "5-6 bullet points",
                    "Medium": "8-10 bullet points with brief sub-details",
                    "Detailed": "12-15 bullet points with sub-details and examples"
                }
                style_map = {
                    "Bullet Points": "Use clear bullet points with bold key terms.",
                    "Paragraph": "Write as flowing paragraphs.",
                    "Table": "Present as a markdown table: Concept | Explanation."
                }
                prompt = f"""You are an expert academic editor creating a revision-ready summary.

NOTES:
\"\"\"
{notes_summary}
\"\"\"

Length: {length_map[summary_length]}
Format: {style_map[summary_style]}

Rewrite in clear, simple language. End with "💡 Exam Tip:" highlighting the most likely exam point."""
                summary = call_gemini(prompt)
                if summary.startswith("⚠️") or summary.startswith("❌"):
                    st.error(summary)
                else:
                    st.session_state.summary_history.append({"role": "assistant", "content": summary})
                    st.session_state.stats["summaries_made"] += 1
                    with st.chat_message("assistant"):
                        st.markdown(summary)

    summary_followup = st.chat_input("Ask to refine (e.g., 'make it shorter')...", key="summary_chat")
    if summary_followup and st.session_state.summary_history:
        st.session_state.summary_history.append({"role": "user", "content": summary_followup})
        with st.chat_message("user"):
            st.markdown(summary_followup)
        with st.chat_message("assistant"):
            with st.spinner("Refining..."):
                prompt = f"""Previous summary:
{st.session_state.summary_history[-2]['content']}

User's request: {summary_followup}

Return the full revised summary."""
                updated = call_gemini(prompt)
                if updated.startswith("⚠️") or updated.startswith("❌"):
                    st.error(updated)
                else:
                    st.markdown(updated)
                    st.session_state.summary_history.append({"role": "assistant", "content": updated})

    col_a, col_b = st.columns(2)
    with col_a:
        if st.session_state.summary_history:
            last_summary = st.session_state.summary_history[-1]["content"]
            st.download_button("⬇️ Download Summary", data=last_summary, file_name="summary.txt", mime="text/plain")
    with col_b:
        if st.session_state.summary_history:
            if st.button("🗑️ Clear Summary", key="clear_summary"):
                st.session_state.summary_history = []
                st.rerun()

# ======================================================
# TAB 4: FLASHCARDS
# ======================================================
with tab4:
    st.subheader("Generate Flashcards")

    with st.expander("📋 Provide your notes", expanded=True):
        notes_flash = notes_input_block("flash")

    num_cards = st.slider("Number of flashcards", min_value=3, max_value=20, value=8)

    if "flashcards" not in st.session_state:
        st.session_state.flashcards = []

    if st.button("🗂️ Generate Flashcards", key="btn_flash", type="primary"):
        if not notes_flash.strip():
            st.warning("⚠️ Please provide your notes first.")
        else:
            with st.spinner("Creating flashcards..."):
                prompt = f"""You are creating study flashcards from these notes.

NOTES:
\"\"\"
{notes_flash}
\"\"\"

Create exactly {num_cards} flashcards covering the most important terms/concepts.
Format EXACTLY like this, one per line, nothing else:
TERM: [term or question] || DEFINITION: [concise 1-2 sentence answer]

Do not number them. Do not add any other text before or after."""
                result = call_gemini(prompt)
                if result.startswith("⚠️") or result.startswith("❌"):
                    st.error(result)
                else:
                    cards = []
                    for line in result.split("\n"):
                        if "||" in line and "TERM:" in line and "DEFINITION:" in line:
                            try:
                                term = line.split("TERM:")[1].split("||")[0].strip()
                                definition = line.split("DEFINITION:")[1].strip()
                                cards.append((term, definition))
                            except IndexError:
                                continue
                    if not cards:
                        st.warning("⚠️ Could not generate flashcards from the notes. Please try with more detailed notes.")
                    else:
                        st.session_state.flashcards = cards
                        st.session_state.stats["flashcards_made"] += 1

    if st.session_state.flashcards:
        st.markdown(f"**{len(st.session_state.flashcards)} flashcards generated** — click each to reveal the answer.")
        for i, (term, definition) in enumerate(st.session_state.flashcards):
            with st.expander(f"🃏 {term}"):
                st.markdown(f'<div class="flashcard-def">{definition}</div>', unsafe_allow_html=True)

        flashcard_text = "\n\n".join([f"Q: {t}\nA: {d}" for t, d in st.session_state.flashcards])
        col_a, col_b = st.columns(2)
        with col_a:
            st.download_button("⬇️ Download Flashcards", data=flashcard_text, file_name="flashcards.txt", mime="text/plain")
        with col_b:
            if st.button("🗑️ Clear Flashcards", key="clear_flash"):
                st.session_state.flashcards = []
                st.rerun()

# ---------------- FOOTER ----------------
st.markdown("---")
st.caption("Built with Streamlit + Google Gemini API | StudyForge-NeuralMinds")
