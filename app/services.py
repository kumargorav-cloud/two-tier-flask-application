import os
import json
import urllib.request
import urllib.error
import time


def analyze_resume(resume_text: str, job_description: str, job_title: str) -> dict:
    # api_key = os.environ.get("GEMINI_API_KEY")
    # model = "gemini-2.0-flash-lite"
    # url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
    api_key = os.environ.get("GROQ_API_KEY")
    url = "https://api.groq.com/openai/v1/chat/completions"

    prompt = f"""You are an expert technical recruiter and career coach.
Analyze the following resume against the job description and return a structured JSON analysis.

JOB TITLE: {job_title}

JOB DESCRIPTION:
{job_description}

RESUME:
{resume_text}

Return ONLY valid JSON with this exact structure (no markdown, no extra text):
{{
  "match_score": <integer 0-100>,
  "summary": "<2-3 sentence overall assessment>",
  "strengths": ["<strength 1>", "<strength 2>", "<strength 3>"],
  "gaps": ["<gap 1>", "<gap 2>", "<gap 3>"],
  "recommendations": ["<rec 1>", "<rec 2>", "<rec 3>"]
}}

Score guide: 85-100 = excellent fit, 65-84 = good fit, 40-64 = partial fit, 0-39 = mismatch."""

    # payload = json.dumps({
    #     "contents": [{"parts": [{"text": prompt}]}],
    #     "generationConfig": {"temperature": 0.3, "maxOutputTokens": 4096},
    # }).encode("utf-8")
    payload = json.dumps({
    "model": "llama-3.3-70b-versatile",
    "messages": [{"role": "user", "content": prompt}],
    "temperature": 0.3,
    "max_tokens": 4096,
}).encode("utf-8")

    # req = urllib.request.Request(
    #     url,
    #     data=payload,
    #     headers={"Content-Type": "application/json"},
    #     method="POST",
    # )
    req = urllib.request.Request(
    url,
    data=payload,
    headers={
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}",
        "User-Agent": "Mozilla/5.0",
    },
    method="POST",
)

    
# replace your try/except block with this:
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            break  # success, exit loop
        except urllib.error.HTTPError as e:
            error_body = e.read().decode("utf-8")
            print(f"[API Error] HTTP {e.code}: {error_body}")
            if e.code in (429, 503) and attempt < 2:
                print(f"Retrying in 15 seconds... (attempt {attempt + 1}/3)")
                time.sleep(15)
                continue
            raise Exception(f"API error {e.code}: {error_body}")
    # raw = data["candidates"][0]["content"]["parts"][0]["text"].strip()
    raw = data["choices"][0]["message"]["content"].strip()

    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
        raw = raw.strip()

    return json.loads(raw)


def extract_text_from_pdf(file_storage) -> str:
    import PyPDF2
    import io
    reader = PyPDF2.PdfReader(io.BytesIO(file_storage.read()))
    text = ""
    for page in reader.pages:
        text += page.extract_text() or ""
    return text.strip()