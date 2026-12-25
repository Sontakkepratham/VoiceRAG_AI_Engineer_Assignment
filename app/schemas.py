from pydantic import BaseModel, ConfigDict, Field, field_validator


class QueryRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    query: str = Field(min_length=1, max_length=500)


class Source(BaseModel):
    title: str
    url: str = ""


class QueryResponse(BaseModel):
    answer: str
    source_type: str
    sources: list[Source] = Field(default_factory=list)
    retrieval_score: float | None = None
    external_search_used: bool = False
    cache_hit: bool = False


class VoiceResponse(QueryResponse):
    transcript: str


class HealthResponse(BaseModel):
    status: str
