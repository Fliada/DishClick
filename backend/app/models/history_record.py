from pydantic import BaseModel


class HistoryRecord(BaseModel):
    id: int
    timestamp: str
    query: str
