"""
FastAPI 추론 서버
Bang Chan 페르소나 채팅 API — SSE 스트리밍 응답
"""

import json
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from server import inference, session


@asynccontextmanager
async def lifespan(app: FastAPI):
    """서버 시작 시 모델 1회 로딩."""
    inference.get_engine()
    yield


app = FastAPI(title="Virtual Idol LLM", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    session_id: str
    message: str


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/chat")
def chat(req: ChatRequest):
    """SSE 스트리밍 채팅 엔드포인트.

    Response format:
        data: "토큰"\n\n   (JSON 인코딩된 토큰)
        data: [DONE]\n\n   (스트림 종료 신호)
    """
    memory = session.get_or_create(req.session_id)
    memory.add_user(req.message)
    messages = memory.get_messages()

    def generate():
        tokens = []
        for token in inference.stream(messages):
            tokens.append(token)
            yield f"data: {json.dumps(token, ensure_ascii=False)}\n\n"
        memory.add_assistant("".join(tokens))
        yield "data: [DONE]\n\n"

    return StreamingResponse(generate(), media_type="text/event-stream")
