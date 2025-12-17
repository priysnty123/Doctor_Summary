from openai import OpenAI
from app.config import OPENAI_API_KEY
from app.services.preprocess import clean_ocr_output

client = OpenAI(api_key=OPENAI_API_KEY) if OPENAI_API_KEY else None

def summarize_medical_report(text: str) -> str:
    """
    Generates a full medical summary using GPT-4o.
    """

    text = clean_ocr_output(text)

    prompt = f"""
You are an expert medical AI.
Summarize the following medical report in structured format.

OUTPUT FORMAT:
1. Patient Information (if available)
2. Key Findings
3. Abnormal Lab Values (with interpretation)
4. Possible Medical Causes
5. Critical Alerts (if any)
6. Doctor Summary
7. Patient-Friendly Summary
8. Recommended Follow-up Actions

--- REPORT TEXT ---
{text}
"""

    if not client:
        # Safe fallback for local dev without API key
        return """Doctor Summary: Placeholder summary for local dev without OpenAI key.\nPatient-Friendly Summary: Placeholder patient summary.\nFollow-up Recommendations: Consider adding API key.\nKey Findings: Finding A; Finding B"""

    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {"role": "system", "content": "You are a medical summarization engine."},
            {"role": "user", "content": prompt}
        ]
    )

    return response.choices[0].message["content"]
