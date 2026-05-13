# Nestack Assessment Submission

## Tech Stack
- FastAPI
- Gemini 2.5 Flash Lite
- Python

## Setup Instructions

1. Create virtual environment
2. Install requirements

pip install -r requirements.txt

3. Run server

uvicorn main:app --reload

## API Endpoint

POST /extract

## Model Used

Gemini 2.5 Flash Lite

## Prompt Strategy

The prompt instructs Gemini to:
- extract structured fields
- generate per-field confidence scores
- return null for missing values
- use valid JSON format

## Review Logic

If confidence < 0.75:
- needs_review = true

If any field requires review:
- review_required = true