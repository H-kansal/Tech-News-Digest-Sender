from typing import TypedDict, List, Dict, Any,Annotated
from pydantic import BaseModel, Field

def merge_articles(left: List[Any], right: List[Any]) -> List[Any]:
    return (left or []) + (right or [])

class AgentClass(TypedDict):
    hours:int
    top_n:int
    articles:Annotated[List[Any], merge_articles]
    selectedArticles:List[Any]
    digests:List[Any]
    digest_ranking:List[Any]

class FinalDigestOutput(BaseModel):
    key_points: List[str] = Field(
        default_factory=list,
        description="2–5 consolidated key takeaways."
    )

    summary: str = Field(
        default="",
        description="One concise paragraph summarizing the entire article or video."
    )