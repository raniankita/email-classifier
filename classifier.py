import os, json
from typing import Literal
from dotenv import load_dotenv
from openai import OpenAI
from pydantic import BaseModel, ValidationError

load_dotenv()

client = OpenAI(
    base_url="https://api.groq.com/openai/v1",
    api_key=os.getenv("GROQ_API_KEY"),
)

MODEL = "openai/gpt-oss-120b"  # Groq docs me current naam check kar lena

class EmailResult(BaseModel):
    category: Literal["delivery", "payment", "refund", "product_issue", "general_query", "other"]
    urgency: Literal["low", "medium", "high"]
    sentiment: Literal["positive", "neutral", "negative"]
    summary: str

SYSTEM_PROMPT = """You are an email classifier for a customer support team.
Return ONLY a JSON object with these keys:
- category: one of delivery, payment, refund, product_issue, general_query, other
- urgency: one of low, medium, high
- sentiment: one of positive, neutral, negative
- summary: one short sentence
No extra text."""

def classify_email(text: str) -> EmailResult:
    for attempt in range(2):  # ek baar retry
        response = client.chat.completions.create(
            model=MODEL,
            temperature=0,
            response_format={"type": "json_object"},
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": text},
            ],
        )
        raw = response.choices[0].message.content
        try:
            return EmailResult(**json.loads(raw))
        except (json.JSONDecodeError, ValidationError):
            if attempt == 1:
                raise