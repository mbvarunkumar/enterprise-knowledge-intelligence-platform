
from pydantic import BaseModel, Field, ConfigDict


class LoginRequest(BaseModel):

    user_id: str = Field(
        min_length=1,
        max_length=100
    )

    password: str = Field(
        min_length=1,
        max_length=256
    )


class TokenResponse(BaseModel):

    access_token: str
    token_type: str
    expires_in: int


class UserResponse(BaseModel):

    user_id: str
    name: str
    department: str
    roles: list[str]
    allowed_departments: list[str]


class ChatRequest(BaseModel):

    model_config = ConfigDict(extra="forbid")

    question: str = Field(
        min_length=1,
        max_length=4000
    )

    session_id: str | None = None

    department: str | None = None

    top_k: int = Field(
        default=5,
        ge=1,
        le=10
    )


class SourceResponse(BaseModel):

    source_id: str
    chunk_id: str
    filename: str
    department: str
    file_type: str
    page: str | int | None = None
    rerank_score: float | None = None


class ChatResponse(BaseModel):

    session_id: str
    user_id: str
    question: str
    standalone_question: str
    answer: str

    sources: list[SourceResponse]

    allowed_departments: list[str]

    status: str
    retrieved_chunks: int
    query_rewritten: bool
    history_messages: int

    latency_seconds: float
    rewrite_latency_seconds: float
    rag_latency_seconds: float

    token_usage: dict

    model: str | None = None


class HistoryMessage(BaseModel):

    role: str
    content: str
    timestamp: str


class SessionHistoryResponse(BaseModel):

    session_id: str
    messages: list[HistoryMessage]


class HealthResponse(BaseModel):

    status: str
    service: str
