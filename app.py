import os
import streamlit as st
from groq import Groq
from docx import Document
from io import BytesIO

# -------------------------------
# Load API Key safely
# -------------------------------
GROQ_API_KEY = os.getenv("GROQ_API_KEY") or st.secrets.get("GROQ_API_KEY")

if not GROQ_API_KEY:
    st.error("❌ GROQ_API_KEY is not set. Please add it in Streamlit Secrets.")
    st.stop()

# Initialize Groq client
client = Groq(api_key=GROQ_API_KEY)

# -------------------------------
# Sidebar (Developer Info)
# -------------------------------
st.sidebar.title("👨‍💻 Developer")
st.sidebar.info("App developed by **Najaf Ali Sharqi**")

# -------------------------------
# Streamlit App UI
# -------------------------------
st.set_page_config(page_title="Lesson Plan Generator", page_icon="📘")
st.title("📘 AI Lesson Plan Generator")
st.markdown("Generate structured **lesson plans** using Groq LLaMA3 model and the BOPPPS framework.")

# Input fields
col1, col2 = st.columns(2)
with col1:
    class_ = st.text_input("Class", placeholder="e.g., Grade 6")
    subject = st.text_input("Subject", placeholder="e.g., Science")
    topic = st.text_input("Topic", placeholder="e.g., Photosynthesis")
    teacher = st.text_input("Teacher Name", placeholder="e.g., Mr. Ali")
with col2:
    students = st.number_input("Number of Students", min_value=1, value=30)
    duration = st.number_input("Lesson Duration (minutes)", min_value=10, value=40)
    date = st.date_input("Lesson Date")

# Generate button
if st.button("✨ Generate Lesson Plan"):
    with st.spinner("Generating lesson plan... ⏳"):
        try:
            # Prompt for Groq model
            prompt = f"""
            Create a structured lesson plan.

            Class: {class_}
            Subject: {subject}
            Topic: {topic}
            Number of Students: {students}
            Duration: {duration} minutes
            Date: {date}
            Teacher: {teacher}

            Use BOPPPS model (Bridge, Objective, Pre-assessment, Participatory learning,
            Post-assessment, Summary). Write in simple teacher-friendly language.
            """

            response = client.chat.completions.create(
                model="llama3-8b-8192",  # Groq model
                messages=[{"role": "user", "content": prompt}],
                temperature=0.7,
                max_tokens=800,
            )

            lesson_plan = response.choices[0].message.content

            # -------------------------------
            # Show Table of Inputs
            # -------------------------------
            st.markdown("## 📑 Lesson Plan")
            st.markdown("### 🔎 Lesson Details")
            details = f"""
            | **Class** | **Subject** | **Topic** | **Students** | **Duration** | **Date** | **Teacher** |
            |-----------|-------------|-----------|--------------|--------------|----------|-------------|
            | {class_} | {subject} | {topic} | {students} | {duration} minutes | {date} | {teacher} |
            """
            st.markdown(details)

            # -------------------------------
            # Show Lesson Plan
            # -------------------------------
            st.markdown("### 📘 Generated Lesson Plan")
            st.write(lesson_plan)

            # -------------------------------
            # Generate Word Document
            # -------------------------------
            doc = Document()
            doc.add_heading("Lesson Plan", level=1)

            # Add table for details
            table = doc.add_table(rows=2, cols=7)
            hdr_cells = table.rows[0].cells
            hdr_cells[0].text = "Class"
            hdr_cells[1].text = "Subject"
            hdr_cells[2].text = "Topic"
            hdr_cells[3].text = "Students"
            hdr_cells[4].text = "Duration"
            hdr_cells[5].text = "Date"
            hdr_cells[6].text = "Teacher"

            row_cells = table.rows[1].cells
            row_cells[0].text = str(class_)
            row_cells[1].text = str(subject)
            row_cells[2].text = str(topic)
            row_cells[3].text = str(students)
            row_cells[4].text = f"{duration} minutes"
            row_cells[5].text = str(date)
            row_cells[6].text = str(teacher)

            doc.add_paragraph("\n")
            doc.add_paragraph(lesson_plan)

            # Save to BytesIO
            buffer = BytesIO()
            doc.save(buffer)
            buffer.seek(0)

            st.download_button(
                label="📥 Download Lesson Plan (Word)",
                data=buffer,
                file_name="lesson_plan.docx",
                mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            )

        except Exception as e:
            st.error(f"Error: {e}")
