import logging

from fastapi import FastAPI

from app.workflow import MyWorkflow

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")

logger = logging.getLogger(__name__)
app = FastAPI()


@app.get("/health")
async def health_check() -> dict[str, str]:
    """Health check endpoint to verify the API is running."""
    logger.info("Health check requested")
    return {"status": "ok"}


@app.post("/chat/")
async def chat_endpoint(user_question: str, session_id: str | None = None) -> str:
    workflow = MyWorkflow()
    return await workflow.run(user_question=user_question)
