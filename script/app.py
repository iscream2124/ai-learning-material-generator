import streamlit as st
import os
import google.generativeai as genai
from pptx import Presentation
from pptx.util import Inches, Pt
import base64
import time
import requests
from io import BytesIO
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# --- CONFIG ---
st.set_page_config(page_title="AI Learning Material", layout="centered")

# Get API key from environment variable
api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    st.error("❌ GEMINI_API_KEY 환경변수가 설정되지 않았습니다. .env 파일을 확인해주세요.")
    st.stop()

genai.configure(api_key=api_key)

image_model = genai.GenerativeModel('gemini-2.5-flash-image-preview')
text_model = genai.GenerativeModel('gemini-2.5-flash')

# --- UI: Header ---
st.title("📚 AI-Powered Learning Material Generator")
st.markdown("Generate labeled diagrams and explanations for middle school topics using Gemini AI.")

# --- Step 0: Topic Selection + Manual Input ---
default_topics = ["Water Cycle", "Solar System", "Digestive System"]

# Mode selection
mode = st.radio("생성 모드 선택:", ["🖼️ 이미지 + 텍스트", "📝 텍스트만"], help="이미지 생성 시 API 할당량이 소모됩니다.")

# Multiselect with **no default selected**
topics_selected = st.multiselect("Select topics:", default_topics)

# Manual topics input as multi-line text area (one topic per line)
custom_topics_input = st.text_area("Add custom topics (one per line):")

# Process manual topics: split lines, strip, remove empty
custom_topics = [t.strip() for t in custom_topics_input.split('\n') if t.strip()]

# Combine and remove duplicates while keeping order
all_topics = list(dict.fromkeys(topics_selected + custom_topics))

if st.button("🔄 Generate Educational Content") and all_topics:
    if mode == "🖼️ 이미지 + 텍스트":
        st.info("Generating images and explanations. This may take a minute...")
    else:
        st.info("Generating text explanations only. This will be faster...")

    image_files = []
    text_only_topics = []

    progress = st.progress(0)
    total = len(all_topics)

    for i, topic in enumerate(all_topics, start=1):
        if mode == "🖼️ 이미지 + 텍스트":
            try:
                # --- Step 1: Generate image prompt ---
                img_prompt_request = f"""
                Generate an image prompt for an educational diagram of '{topic}'.
                1. The style should be simple, colorful, and clear.
                2. It must look like a labeled diagram, not abstract art or a story.
                3. Make sure labels are easy to read for middle school students.
                4. Avoid extra creativity or storytelling, focus on clarity and accuracy.
                Output only the image prompt.
                """
                
                # Add delay to avoid quota issues
                time.sleep(2)
                img_prompt = text_model.generate_content(img_prompt_request).text.strip()

                # --- Step 2: Generate image ---
                time.sleep(3)  # Additional delay for image generation
                response = image_model.generate_content(img_prompt)

                img_data = None
                for part in response.candidates[0].content.parts:
                    if part.inline_data and part.inline_data.mime_type.startswith("image/"):
                        img_data = part.inline_data.data
                        break

                if img_data:
                    filename = f"{topic.replace(' ', '_')}.png"
                    with open(filename, "wb") as f:
                        f.write(img_data)
                    image_files.append((filename, topic, topic))
                    st.image(filename, caption=f"{topic} Diagram", width=500)
                else:
                    st.warning(f"⚠️ Image not generated for: {topic}")
                    text_only_topics.append(topic)

            except Exception as e:
                if "quota" in str(e).lower() or "429" in str(e):
                    st.error(f"🚫 API 할당량 초과: {topic}")
                    st.info("💡 할당량이 초과되었습니다. 텍스트 설명만 생성합니다.")
                    text_only_topics.append(topic)
                else:
                    st.warning(f"⚠️ 오류 발생 ({topic}): {str(e)}")
                    text_only_topics.append(topic)
        else:
            # Text-only mode
            text_only_topics.append(topic)
            st.info(f"📝 {topic} - 텍스트 설명 생성 중...")

        progress.progress(i / total)

    if image_files:
        st.success(f"✅ {len(image_files)}개 이미지가 생성되었습니다!")
    if text_only_topics:
        st.info(f"📝 {len(text_only_topics)}개 주제는 텍스트 설명만 생성됩니다.")

    # --- Step 3: Generate PowerPoint ---
    prs = Presentation()

    # Add slides for topics with images
    for filename, title, topic in image_files:
        # Slide 1: Image + Title (using slide title placeholder)
        slide1 = prs.slides.add_slide(prs.slide_layouts[5])
        title_shape = slide1.shapes.title
        title_shape.text = title
        title_shape.text_frame.paragraphs[0].font.size = Pt(24)
        slide1.shapes.add_picture(filename, Inches(1), Inches(1.5), height=Inches(3.5))

        # Slide 2: Explanation + Title (using slide title placeholder)
        try:
            explanation_prompt = f"""
            Write a simple, clear explanation for middle school students about: {topic}.
            1. Start with a one-sentence definition of {topic}.
            2. Then explain the key ideas in 3–4 short sentences.
            3. Keep it under 100 words.
            4. Use simple words, avoid storytelling tone.
            """
            time.sleep(1)  # Small delay
            explanation = text_model.generate_content(explanation_prompt).text.strip()
        except Exception as e:
            explanation = f"{topic}에 대한 기본 설명입니다. 이 주제는 중요한 학습 내용으로, 학생들이 이해해야 할 핵심 개념들을 포함합니다."

        slide2 = prs.slides.add_slide(prs.slide_layouts[5])
        title_shape2 = slide2.shapes.title
        title_shape2.text = f"{title} - Explanation"
        title_shape2.text_frame.paragraphs[0].font.size = Pt(24)

        text_box = slide2.shapes.add_textbox(Inches(0.5), Inches(1.2), Inches(8), Inches(5))
        tf = text_box.text_frame
        tf.word_wrap = True
        para = tf.add_paragraph()
        para.text = explanation
        para.font.size = Pt(16)

    # Add slides for text-only topics
    for topic in text_only_topics:
        # Title slide
        slide1 = prs.slides.add_slide(prs.slide_layouts[5])
        title_shape = slide1.shapes.title
        title_shape.text = topic
        title_shape.text_frame.paragraphs[0].font.size = Pt(24)
        
        # Add a placeholder text
        text_box = slide1.shapes.add_textbox(Inches(1), Inches(2), Inches(8), Inches(3))
        tf = text_box.text_frame
        tf.word_wrap = True
        para = tf.add_paragraph()
        para.text = f"{topic}에 대한 상세한 설명이 여기에 표시됩니다."
        para.font.size = Pt(18)

        # Explanation slide
        try:
            explanation_prompt = f"""
            Write a simple, clear explanation for middle school students about: {topic}.
            1. Start with a one-sentence definition of {topic}.
            2. Then explain the key ideas in 3–4 short sentences.
            3. Keep it under 100 words.
            4. Use simple words, avoid storytelling tone.
            """
            time.sleep(1)  # Small delay
            explanation = text_model.generate_content(explanation_prompt).text.strip()
        except Exception as e:
            explanation = f"{topic}에 대한 기본 설명입니다. 이 주제는 중요한 학습 내용으로, 학생들이 이해해야 할 핵심 개념들을 포함합니다."

        slide2 = prs.slides.add_slide(prs.slide_layouts[5])
        title_shape2 = slide2.shapes.title
        title_shape2.text = f"{topic} - Explanation"
        title_shape2.text_frame.paragraphs[0].font.size = Pt(24)

        text_box = slide2.shapes.add_textbox(Inches(0.5), Inches(1.2), Inches(8), Inches(5))
        tf = text_box.text_frame
        tf.word_wrap = True
        para = tf.add_paragraph()
        para.text = explanation
        para.font.size = Pt(16)

    pptx_filename = "AI_Learning_Material.pptx"
    prs.save(pptx_filename)

    # --- Download Link ---
    def get_binary_file_downloader_html(file_path, file_label='File'):
        with open(file_path, 'rb') as f:
            data = f.read()
        b64 = base64.b64encode(data).decode()
        href = f'<a href="data:application/octet-stream;base64,{b64}" download="{file_path}">📥 Download {file_label}</a>'
        return href

    st.markdown("---")
    st.markdown(get_binary_file_downloader_html(pptx_filename, 'PowerPoint'), unsafe_allow_html=True)
    st.balloons()

else:
    st.info("Select at least one topic or add custom topics (one per line), then click 'Generate Educational Content'.")
