# app.py
from dotenv import load_dotenv
import os
import io
import base64
import streamlit as st
from PIL import Image
import pdf2image
from google.genai import Client, types

# Load .env
load_dotenv()
API_KEY = os.getenv("GOOGLE_API_KEY")
if not API_KEY:
    st.error("Please set GOOGLE_API_KEY in your .env")
    st.stop()

# Initialize client
client = Client(api_key=API_KEY)

# Optional: Poppler path (Windows)
POPPLER_PATH = r"C:\Users\akhil\miniconda3\Library\bin"  # adjust if needed

# Convert first PDF page to base64 image
def convert_pdf_to_base(uploaded_file):
    try:
        images = pdf2image.convert_from_bytes(
            uploaded_file.read(), poppler_path=POPPLER_PATH
        )
    except Exception as e:
        st.error(f"PDF conversion error: {e}")
        return None

    first_page = images[0]
    img_bytes = io.BytesIO()
    first_page.save(img_bytes, format="JPEG")
    encoded = base64.b64encode(img_bytes.getvalue()).decode()

    return [
        {"mime_type": "image/jpeg", "data": encoded}
    ]

# Call Gemini and return the text
def get_gemini_response(prompt_text, pdf_content):
    if pdf_content is None:
        return None

    # Prepare "contents" list: text prompt + image part
    contents = [
        prompt_text,
        types.Part.from_bytes(
            data=base64.b64decode(pdf_content[0]["data"]),
            mime_type=pdf_content[0]["mime_type"]
        )
    ]

    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",  # working model
            contents=contents
        )
        return response.text
    except Exception as e:
        st.error(f"Generative AI request failed: {e}")
        return None

# -------- Streamlit App --------
# -------- Streamlit App --------
st.set_page_config(page_title="ATS Resume Expert")
st.header("ATS Tracking System")

job_desc = st.text_area("Job Description:")
uploaded_file = st.file_uploader("Upload your resume (PDF):", type=["pdf"])

# Buttons
evaluate_btn = st.button("Evaluate Resume")
match_btn = st.button("Percentage Match")
skills_btn = st.button("Highlight Skills")
experience_btn = st.button("Summarize Experience")
improve_btn = st.button("Improvement Suggestions")

# Prompts
prompt_evaluate = """
You are an experienced Technical HR Manager.
Review the resume vs job description. Highlight strengths & weaknesses.
"""

prompt_match = """
You are an ATS expert. Evaluate resume vs job description.
Give % match, missing keywords, then final thoughts.
"""

prompt_skills = """
You are a career coach.
Extract key technical and soft skills from the resume and list them neatly.
"""

prompt_experience = """
You are a professional HR manager.
Summarize the candidate's work experience, highlighting roles, responsibilities, and achievements.
"""

prompt_improve = """
You are an experienced recruiter.
Analyze the resume and suggest improvements to make it more appealing for the job description.
"""

# Helper function to handle button actions
def handle_button(prompt):
    if uploaded_file:
        pdf_content = convert_pdf_to_base(uploaded_file)
        result = get_gemini_response(prompt + "\n" + job_desc, pdf_content)
        if result:
            st.subheader("Result")
            st.write(result)
    else:
        st.warning("Upload a resume first!")

# Button actions
if evaluate_btn:
    handle_button(prompt_evaluate)
elif match_btn:
    handle_button(prompt_match)
elif skills_btn:
    handle_button(prompt_skills)
elif experience_btn:
    handle_button(prompt_experience)
elif improve_btn:
    handle_button(prompt_improve)
