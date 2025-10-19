from ddtrace.llmobs.decorators import task, workflow
from openai.types.chat import (
    ChatCompletionAssistantMessageParam,
    ChatCompletionUserMessageParam,
)

from app.internals import GUARDRAIL_FAILURE_MESSAGE, answer_question, example_traced_operation, validate_response


class MyWorkflow:
    @task
    async def start(self, user_question: str) -> ChatCompletionUserMessageParam:
        if user_question.lower() == "exception":
            raise ValueError("Simulated exception for testing purposes")
        await example_traced_operation()
        return ChatCompletionUserMessageParam(role="user", content=user_question)

    @task
    async def assistant(self, user_message: ChatCompletionUserMessageParam) -> ChatCompletionAssistantMessageParam:
        return await answer_question(user_message)

    @task
    async def guardrail(
        self,
        user_message: ChatCompletionUserMessageParam,
        assistant_message: ChatCompletionAssistantMessageParam,
    ) -> str:
        guardrail_response = await validate_response(user_message, assistant_message)
        return assistant_message.content if guardrail_response.is_compliant else GUARDRAIL_FAILURE_MESSAGE

    @workflow
    async def run(self, user_question: str) -> str:
        user_message = await self.start(user_question)
        assistant_message = await self.assistant(user_message)
        return await self.guardrail(user_message, assistant_message)
