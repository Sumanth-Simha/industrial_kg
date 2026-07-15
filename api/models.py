from pydantic import BaseModel

class QueryRequest(BaseModel):
    question: str


class QueryResponse(BaseModel):
    question: str
    cypher: str
    answer: str
    execution_time: float
    records: list   