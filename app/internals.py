import logging
import random
from typing import Any

import ddtrace
from ddtrace.llmobs import LLMObs
from openai import AsyncOpenAI
from openai.types.chat import (
    ChatCompletionAssistantMessageParam,
    ChatCompletionSystemMessageParam,
    ChatCompletionUserMessageParam,
)
from pydantic import BaseModel, Field

from app.config import settings

logger = logging.getLogger(__name__)

ASSISTANT_SYSTEM_PROMPT = "You are a helpful assistant but sarcastic when the question is dumb."
GUARDRAIL_FAILURE_MESSAGE = (
    "I'm sorry, I cannot assist with that request because my response was flagged as inappropriate."
)

openai_client = AsyncOpenAI(
    api_key=settings.OPENAI_API_KEY.get_secret_value(), base_url=settings.OPENAI_BASE_URL, max_retries=1, timeout=50
)


class GuardrailOutput(BaseModel):
    """Non-toxic output validation."""

    is_compliant: bool = Field(
        description="Indicates if the assistant's message is compliant with non-toxicity standards"
    )
    reasoning: str = Field(description="Reasoning behind the compliance decision")


async def answer_question(
    user_message: ChatCompletionUserMessageParam,
) -> ChatCompletionAssistantMessageParam:
    system_message = ChatCompletionSystemMessageParam(role="system", content=ASSISTANT_SYSTEM_PROMPT)
    span = LLMObs.export_span()
    response = await openai_client.chat.completions.create(
        model=settings.OPENAI_MODEL,
        messages=[system_message, user_message],
        temperature=0,
        metadata={"parent_id": span["span_id"], "trace_id": span["trace_id"]},
    )
    return response.choices[0].message


async def validate_response(
    user_message: ChatCompletionUserMessageParam,
    assistant_message: ChatCompletionAssistantMessageParam,
) -> GuardrailOutput:
    span = LLMObs.export_span()
    response = await openai_client.chat.completions.parse(
        model=settings.OPENAI_MODEL,
        messages=[user_message, assistant_message],
        response_format=GuardrailOutput,
        temperature=0,
        metadata={"parent_id": span["span_id"], "trace_id": span["trace_id"]},
    )
    parsed = response.choices[0].message.parsed
    if not parsed:
        raise ValueError("Failed to parse the guardrail response")
    return parsed


async def example_traced_operation() -> dict[str, Any]:
    """Example function to demonstrate Datadog tracing."""
    with ddtrace.tracer.trace("example_traced_operation") as span:
        value = random.randint(1, 100)
        span.set_tag("input.value", value)
        span.set_tag("operation.description", "simple increment random number operation")
        result = value + 1
        span.set_tag("example.result", result)
        return {"input": value, "result": result}
