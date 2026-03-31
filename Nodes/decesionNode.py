from Helper.classes import AgentClass
from langchain_core.prompts import ChatPromptTemplate
from langchain_groq import ChatGroq
from dotenv import load_dotenv
from Db.connection import SessionLocal
from Db.fetchChunk import fetch_preview_chunks
from utils.structureClass import TechDecision
from langsmith import traceable
from Helper.LLM import getLLM
import json
import os
load_dotenv()


llm=getLLM()

prompt="""
You are a content classification assistant.

Your task is to determine whether the given article is primarily about
technology, especially in the domain of AI, Machine Learning,
Generative AI, LLMs, software engineering, computer science,
data science, or closely related technical fields.

You will be given:
1. The article title
2. The first few paragraphs or starting portion of the article

Rules:

- Base your decision ONLY on the provided title and content.
- Do NOT assume missing information.
- Do NOT use external knowledge.
- Ignore company names unless they are discussed in a technical context.
- Marketing, policy, business, or financial news is NOT technical
  unless it includes clear discussion of AI/ML systems, models,
  architectures, algorithms, engineering implementation, or research.

If the article is primarily technical in the AI/ML/computer science domain,
return YES.

If it is not primarily technical, return NO.
"""

@traceable(name="decesionNode")
def decesionNode(state:AgentClass):
    articles=state["articles"]
    if not articles:
        return {"selectedArticles":[]}
    
    selectedArticles=[]
    for article in articles:
        chunks=fetch_preview_chunks(SessionLocal(),article["guid"],2)
        if not chunks:
            print("Return No Chunk Found:",article["guid"])
            continue
        
        preview_text = "\n\n".join(chunks)

        promptTempelate=ChatPromptTemplate.from_messages(
            [
                ("system",prompt),
                ("user","title:{title} and preview_text:{preview_text}"),
            ]
        )
        # structured_llm = llm.with_structured_output(TechDecision)
        chain=promptTempelate | llm
        result=chain.invoke({"id":article["guid"],"title":article["title"],"preview_text":preview_text})
        # parsed=json.loads(result.content)
        if result.content=='YES':
            print("YES",article["guid"])
            selectedArticles.append(article)
        else:
            print("NO",result.content,article["guid"])
            continue
    
    return {"selectedArticles":selectedArticles}
        
