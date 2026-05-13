from fastapi import FastAPI
from pydantic import BaseModel
import google.generativeai as genai
import os
import json
from dotenv import load_dotenv

load_dotenv()

genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

model = genai.GenerativeModel("gemini-2.5-flash-lite")

app = FastAPI()

class InputData(BaseModel):
    text: str

REQUIRED_FIELDS = [
    "vendor_name",
    "amount",
    "currency",
    "date",
    "category",
    "description",
    "invoice_id"
]

@app.post("/extract")
async def extract(data: InputData):

    prompt = f"""
    Extract the following fields from the text.

    Return ONLY valid JSON.

    Fields:
    - vendor_name
    - amount
    - currency
    - date
    - category
    - description
    - invoice_id

    Rules:
    - confidence must be between 0 and 1
    - if field missing use null
    - date format must be YYYY-MM-DD
    - currency should be ISO code like INR or USD
    - category should be one of:
      food, travel, utilities, software, other

    Text:
    {data.text}

    Output Example:
    {{
      "vendor_name": {{
        "value": "AWS",
        "confidence": 0.95
      }}
    }}
    """

    response = model.generate_content(prompt)

    raw_text = response.text.strip()

    print("RAW GEMINI RESPONSE:")
    print(raw_text)

    if raw_text.startswith("```json"):
        raw_text = raw_text.replace("```json", "").replace("```", "").strip()

    try:
        extracted = json.loads(raw_text)
    except Exception as e:
        return {
            "error": "Invalid JSON from Gemini",
            "details": str(e),
            "raw_response": raw_text
        }

    fields = {}
    review_required = False

    for field in REQUIRED_FIELDS:

        field_data = extracted.get(field, {})

        value = field_data.get("value", None)

        confidence = float(field_data.get("confidence", 0.0))

        needs_review = confidence < 0.75

        if needs_review:
            review_required = True

        fields[field] = {
            "value": value,
            "confidence": confidence,
            "needs_review": needs_review
        }

    return {
        "review_required": review_required,
        "fields": fields
    }