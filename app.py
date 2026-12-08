import logging

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict, Field

from classifier import EmailResult, classify_email

logger = logging.getLogger("email-classifier")

app = FastAPI(title="Email Classifier")


class ClassifyRequest(BaseModel):
    """Incoming request body. FastAPI validates it before our code runs."""
    model_config = ConfigDict(str_strip_whitespace=True)

    email: str = Field(min_length=1, max_length=5000, description="Raw email text")


@app.get("/health")
def health():
    return {"status": "ok"}


# Plain `def` (not `async def`) on purpose: classify_email is synchronous and
# blocking, and FastAPI runs plain `def` endpoints in a thread pool so they
# don't freeze the server.
@app.post("/classify", response_model=EmailResult)
def classify(req: ClassifyRequest):
    try:
        return classify_email(req.email)
    except Exception:
        logger.exception("classification failed")
        raise HTTPException(status_code=502, detail="classification failed, try again")