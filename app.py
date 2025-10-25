import os
import streamlit as st
from dotenv import load_dotenv
from audio_to_text import convert_to_wav, transcribe_audio
from summarize import summarize_transcript
from extract_actions import extract_actions
from auth import get_iam_token
from notifications import notify_attendees
from jira_integration import create_jira_task
from fpdf import FPDF
import tempfile

load_dotenv()

# Load sender email credentials
SENDER_EMAIL = os.getenv("SENDER_EMAIL")
SENDER_APP_PASSWORD = os.getenv("SENDER_APP_PASSWORD")

# Load Jira credentials
JIRA_BASE_URL = os.getenv("JIRA_BASE_URL")
JIRA_PROJECT_KEY = os.getenv("JIRA_PROJECT_KEY")
JIRA_EMAIL = os.getenv("JIRA_EMAIL")
JIRA_API_TOKEN = os.getenv("JIRA_API_TOKEN")

st.set_page_config(page_title="AI Meeting Assistant -", layout="wide", page_icon="👩🏻‍💻")

# Styling header and uploader (same CSS from before)
st.markdown(
    """
    <style>
    /* Centered header container */
    .title-container {
        text-align: center;
        margin-bottom: 40px;
        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    }
    /* Title styling */
    .title-container h1 {
        font-size: 3.5rem;
        font-weight: 900;
        display: inline-flex;
        align-items: center;
        gap: 15px;
        color: #00acee; /* cool blue */
        user-select: none;
    }
    /* Subtitle styling */
    .title-container p {
        font-size: 1.25rem;
        color: #888888;
        margin-top: 0.5rem;
        max-width: 600px;
        margin-left: auto;
        margin-right: auto;
    }
    /* Customize file uploader look */
    .css-1d391kg {
        border-radius: 12px !important;
        border: 2px dashed #00acee !important;
        padding: 30px !important;
        background-color: #1a1a1a !important;
        color: #ddd !important;
    }
    /* Center the uploader text */
    .css-1lsmgbg {
        text-align: center !important;
        font-weight: 600;
        font-size: 1.1rem;
    }
    /* Style the browse files button */
    button[kind="secondary"] {
        background-color: transparent !important;
        border: 2px solid #00acee !important;
        color: #00acee !important;
        font-weight: 600;
        padding: 8px 20px;
        border-radius: 8px;
        transition: background-color 0.3s ease;
    }
    button[kind="secondary"]:hover {
        background-color: #00acee !important;
        color: #fff !important;
        cursor: pointer;
    }
    </style>

    <div class="title-container">
        <h1>🧠 AI Meeting Assistant</h1>
        <p>Transcribe meetings, summarize discussions, extract action items, send follow-up notifications and assign tasks.</p>
    </div>
    """,
    unsafe_allow_html=True,
)


def create_pdf(summary, decisions, action_items, filename):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", 'B', 16)
    pdf.cell(0, 10, "Meeting Summary", ln=True)

    pdf.set_font("Arial", '', 12)
    pdf.multi_cell(0, 10, summary or "No summary available.")
    pdf.ln(10)

    pdf.set_font("Arial", 'B', 14)
    pdf.cell(0, 10, "Decisions", ln=True)

    pdf.set_font("Arial", '', 12)
    if decisions:
        for d in decisions:
            pdf.multi_cell(0, 10, f"- {d}")
    else:
        pdf.cell(0, 10, "No decisions extracted.", ln=True)
    pdf.ln(10)

    pdf.set_font("Arial", 'B', 14)
    pdf.cell(0, 10, "Action Items", ln=True)

    pdf.set_font("Arial", '', 12)
    if action_items:
        for a in action_items:
            task = a.get("task", "No task")
            assignee = a.get("assignee", "No assignee")
            deadline = a.get("deadline", "No deadline")
            pdf.multi_cell(0, 10, f"- Task: {task}\n  Assignee: {assignee}\n  Deadline: {deadline}\n")
    else:
        pdf.cell(0, 10, "No action items extracted.", ln=True)

    pdf.output(filename)


def parse_lines(text):
    """Split multiline text into stripped non-empty lines."""
    return [line.strip() for line in text.splitlines() if line.strip()]


uploaded_file = st.file_uploader("📤 Upload your meeting audio (MP3/WAV)", type=["mp3", "wav"])

if uploaded_file is not None:
    audio_path = f"temp_{uploaded_file.name}"
    with open(audio_path, "wb") as f:
        f.write(uploaded_file.read())

    st.audio(audio_path, format="audio/mp3")

    with st.spinner("🔄 Converting to WAV format..."):
        wav_path = convert_to_wav(audio_path)

    with st.spinner("🎙️ Transcribing audio..."):
        transcript = transcribe_audio(wav_path)

    api_key = os.getenv("WATSONX_API_KEY")
    project_id = os.getenv("PROJECT_ID")

    try:
        token = get_iam_token(api_key)

        with st.spinner("🧠 Generating summary..."):
            summary = summarize_transcript(transcript, token, project_id)

        with st.spinner("📌 Extracting action items and decisions..."):
            extracted_data = extract_actions(token, project_id, transcript)

        decisions = extracted_data.get("decisions", []) if extracted_data else []
        action_items = extracted_data.get("action_items", []) if extracted_data else []

        # Create PDF and save in temp file
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp_pdf:
            pdf_path = tmp_pdf.name
        create_pdf(summary, decisions, action_items, pdf_path)

        # Show results inside expanders
        with st.expander("📜 Transcript"):
            st.text_area("Transcript", transcript, height=300)

        with st.expander("📝 Summary"):
            if summary:
                st.text_area("Summary", summary, height=200)
            else:
                st.write("No summary available.")

        with st.expander("✅ Decisions"):
            if decisions:
                for d in decisions:
                    st.markdown(f"- {d}")
            else:
                st.write("No decisions extracted.")

        with st.expander("✅ Action Items"):
            if action_items:
                for a in action_items:
                    st.markdown(f"- **Task:** {a.get('task')}  \n  **Assignee:** {a.get('assignee')}  \n  **Deadline:** {a.get('deadline')}")
            else:
                st.write("No action items extracted.")

        st.markdown(f"📄 [Download Minutes of Meeting]({pdf_path})")

        # Separate attendees inputs for names and emails
        st.markdown("## 👥 Attendees Names")
        attendees_names_text = st.text_area(
            "Enter one attendee name per line.",
            height=150
        )
        st.markdown("## 👥 Attendees Emails")
        attendees_emails_text = st.text_area(
            "Enter one email address per line to receive the minutes of meeting",
            height=150
        )

        attendees_names = parse_lines(attendees_names_text)
        attendees_emails = parse_lines(attendees_emails_text)

        # Create mapping name (lowercase) -> email by index matching
        name_email_map = dict(zip([name.lower() for name in attendees_names], attendees_emails))

        if st.button("Send Notifications"):
            if not attendees_emails:
                st.error("Please enter at least one email address to send notifications.")
            else:
                email_creds = {"sender_email": SENDER_EMAIL, "sender_password": SENDER_APP_PASSWORD}
                generic_body = (
                    "Hello,\n\n"
                    "Please find attached the meeting summary, decisions, and action items.\n\n"
                    "Best regards,\nAI Meeting Assistant"
                )
                notify_attendees(
                    attendee_emails=attendees_emails,
                    action_items=None,
                    email_creds=email_creds,
                    attachment_path=pdf_path,
                    generic_body=generic_body
                )
                st.success("Notifications sent successfully!")

        if st.button("Create Jira Tasks for Action Items"):
            if not all([JIRA_BASE_URL, JIRA_PROJECT_KEY, JIRA_EMAIL, JIRA_API_TOKEN]):
                st.error("Please set all Jira credentials in your .env file.")
            elif not action_items:
                st.warning("No action items to create Jira tasks for.")
            else:
                created_tasks = []
                failed_tasks = []
                for item in action_items:
                    task_name = item.get("task", "No task")
                    assignee_name = item.get("assignee", "").lower()
                    assignee_email = name_email_map.get(assignee_name)

                    deadline = item.get("deadline", "")

                    issue_key = create_jira_task(
                        task=task_name,
                        assignee_email=assignee_email,
                        deadline=deadline,
                        jira_base_url=JIRA_BASE_URL,
                        jira_project_key=JIRA_PROJECT_KEY,
                        jira_email=JIRA_EMAIL,
                        jira_api_token=JIRA_API_TOKEN
                    )
                    if issue_key:
                        created_tasks.append(issue_key)
                    else:
                        failed_tasks.append(task_name)

                if created_tasks:
                    st.success(f"✅ Created Jira tasks: {', '.join(created_tasks)}")
                if failed_tasks:
                    st.error(f"❌ Failed to create Jira tasks for: {', '.join(failed_tasks)}")

    except Exception as e:
        st.error(f"❌ Error: {e}")
