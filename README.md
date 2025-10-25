# AI Meeting Assistant - By IBM Granite

AI Meeting Whisperer is an AI-powered meeting assistant that automates transcription, summarization, action item extraction, and follow-up workflows to improve team productivity and accountability using whisper model

---

## Features

- **Audio Transcription**  
  Transcribes meeting audio using the IBM Granite ASR speech model from Hugging Face for accurate and efficient speech-to-text conversion.

- **Meeting Summarization**  
  Generates concise summaries of meeting transcripts using IBM Granite 3.3 text generation models on the watsonx.ai platform.

- **Action Item & Decision Extraction**  
  Extracts key decisions, action items, assignees, and deadlines as structured data via IBM Granite’s AI models.

- **Minutes of Meeting PDF**  
  Creates professional PDF documents summarizing meeting content for easy sharing.

- **Email Notifications**  
  Sends meeting summaries and minutes as email attachments to attendees.

- **Jira Integration**  
  Automatically creates Jira tasks from extracted action items and assigns them to team members.

- **Streamlit Web App**  
  User-friendly interface to upload audio, view outputs, download reports, send notifications, and manage Jira tasks.

---

## Technologies Used

- IBM Granite 3.3 Models (watsonx.ai platform) for summarization and extraction  
- IBM Granite ASR Speech Model (Hugging Face/FFmeg-Whisper model) for transcription  
- Streamlit for the web interface  
- Python for backend logic  
- Jira REST API for task management  
- SMTP for sending emails

---


