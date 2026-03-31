import os
import io
import pdfplumber
import docx
from groq import Groq

client = Groq(api_key=os.environ.get("GROQ_API_KEY"))
MODEL = "llama3-8b-8192"

RISK_KEYWORDS = {
    "diabetes": 3,
    "hypertension": 4,
    "cancer": 5,
    "thyroid": 2,
    "cholesterol": 2,
    "heart disease": 4,
    "obesity": 3,
    "anemia": 2,
    "kidney disease": 4,
    "liver disease": 4,
    "stroke": 5,
    "arthritis": 2,
    "asthma": 2,
    "depression": 2,
    "anxiety": 1,
}


def extract_text(uploaded_file):
    name = uploaded_file.name.lower()
    try:
        if name.endswith(".pdf"):
            with pdfplumber.open(io.BytesIO(uploaded_file.read())) as pdf:
                text = "\n".join(
                    page.extract_text() or "" for page in pdf.pages
                )
            return text.strip()
        elif name.endswith(".docx"):
            doc = docx.Document(io.BytesIO(uploaded_file.read()))
            return "\n".join(p.text for p in doc.paragraphs).strip()
        elif name.endswith(".txt"):
            return uploaded_file.read().decode("utf-8").strip()
        else:
            return None
    except Exception as e:
        return f"Error reading file: {e}"


def summarize(text):
    prompt = (
        "You are a medical assistant helping a non-medical person understand their health report. "
        "Explain this medical report in simple terms for a normal person. "
        "Include:\n"
        "1. A simple summary of what the report says\n"
        "2. Key health observations and findings\n\n"
        f"Medical Report:\n{text[:4000]}"
    )
    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=1024,
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"Error generating summary: {e}"


def risk_analysis(text):
    text_lower = text.lower()
    score = 0
    detected = []

    for keyword, weight in RISK_KEYWORDS.items():
        if keyword in text_lower:
            score += weight
            detected.append(keyword.title())

    if score < 3:
        level = "Low"
        color = "green"
        emoji = "🟢"
    elif score <= 7:
        level = "Medium"
        color = "orange"
        emoji = "🟡"
    else:
        level = "High"
        color = "red"
        emoji = "🔴"

    return {
        "score": score,
        "level": level,
        "color": color,
        "emoji": emoji,
        "detected": detected,
    }


def generate_recommendations(text):
    prompt = (
        "Based on this medical report, provide personalized diet and lifestyle recommendations. "
        "Structure your response as:\n\n"
        "**Foods to Eat:**\n- List 5-7 beneficial foods\n\n"
        "**Foods to Avoid:**\n- List 5-7 foods to avoid\n\n"
        "**Lifestyle Suggestions:**\n- List 5-7 lifestyle tips\n\n"
        f"Medical Report:\n{text[:4000]}"
    )
    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=1024,
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"Error generating recommendations: {e}"


def chatbot(query, context, chat_history):
    system_prompt = (
        "You are a helpful medical AI assistant. You have access to the user's medical report below. "
        "Answer questions based on the report and provide personalized, helpful advice. "
        "Be empathetic, clear, and always remind users to consult a doctor for serious concerns.\n\n"
        f"MEDICAL REPORT CONTEXT:\n{context[:3000]}"
    )

    messages = [{"role": "system", "content": system_prompt}]

    for msg in chat_history[-10:]:
        messages.append({"role": msg["role"], "content": msg["content"]})

    messages.append({"role": "user", "content": query})

    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            max_tokens=512,
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"Error from chatbot: {e}"
