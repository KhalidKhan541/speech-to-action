"""
API usage example with FastAPI integration.
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from speech_to_action import SpeechRouter

app = FastAPI(
    title="Speech-to-Action API",
    description="REST API for speech-to-action routing",
    version="1.0.0",
)

router = SpeechRouter()


class TranscriptRequest(BaseModel):
    """Request model for transcript input."""
    transcript: str


class BatchRequest(BaseModel):
    """Request model for batch processing."""
    transcripts: list[str]


@app.get("/")
def root():
    """Health check endpoint."""
    return {"status": "healthy", "service": "speech-to-action-router"}


@app.post("/route")
def route_transcript(request: TranscriptRequest):
    """
    Route a single transcript to an action plan.

    Args:
        request: TranscriptRequest with the transcribed text.

    Returns:
        Structured action plan as JSON.
    """
    if not request.transcript.strip():
        raise HTTPException(status_code=400, detail="Transcript cannot be empty")

    result = router.route(request.transcript)
    return result.model_dump()


@app.post("/route/batch")
def route_batch(request: BatchRequest):
    """
    Route multiple transcripts to action plans.

    Args:
        request: BatchRequest with list of transcripts.

    Returns:
        List of structured action plans.
    """
    if not request.transcripts:
        raise HTTPException(status_code=400, detail="Transcripts list cannot be empty")

    results = router.batch_route(request.transcripts)
    return [r.model_dump() for r in results]


@app.get("/intents")
def list_intents():
    """List all supported intent categories."""
    from speech_to_action.intents import IntentCategory
    return {"intents": [intent.value for intent in IntentCategory]}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
