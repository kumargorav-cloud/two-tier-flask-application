import os
import json
import time
import urllib.request
import urllib.error


def analyze_resume(resume_text: str, job_description: str, job_title: str) -> dict:
    api_key = os.environ.get("GEMINI_API_KEY")
    model = "gemini-2.0-flash"
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"

    # Keep prompt short so output tokens are used for the response, not input
    prompt = f"""You are a recruiter. Analyze this resume vs job description. Be concise.

JOB TITLE: {job_title}

JOB DESCRIPTION:
{job_description[:2000]}

RESUME:
{resume_text[:2000]}

Reply with ONLY this JSON, no markdown, no extra text, keep each string under 100 chars:
{{"match_score":75,"summary":"One sentence summary here.","strengths":["strength 1","strength 2","strength 3"],"gaps":["gap 1","gap 2","gap 3"],"recommendations":["rec 1","rec 2","rec 3"]}}"""

    payload = json.dumps({
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "temperature": 0.1,
            "maxOutputTokens": 4096,
        },
    }).encode("utf-8")

    req = urllib.request.Request(
        url,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    for attempt in range(3):
        try:
            with urllib.request.urlopen(req) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            break
        except urllib.error.HTTPError as e:
            error_body = e.read().decode("utf-8")
            print(f"[Gemini Error] HTTP {e.code}: {error_body}")
            if e.code in (503, 429) and attempt < 2:
                time.sleep(5)
                continue
            raise Exception(f"Gemini API error {e.code}: {error_body}")

    raw = data["candidates"][0]["content"]["parts"][0]["text"].strip()
    print(f"[Gemini Raw Response]: {raw}")  # debug — visible in terminal

    # Strip markdown fences if present
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
        raw = raw.strip()

    # Try to extract JSON even if response has extra text
    start = raw.find("{")
    end = raw.rfind("}") + 1
    if start != -1 and end > start:
        raw = raw[start:end]

    return json.loads(raw)


def extract_text_from_pdf(file_storage) -> str:
    import PyPDF2
    import io
    reader = PyPDF2.PdfReader(io.BytesIO(file_storage.read()))
    text = ""
    for page in reader.pages:
        text += page.extract_text() or ""
    return text.strip()
