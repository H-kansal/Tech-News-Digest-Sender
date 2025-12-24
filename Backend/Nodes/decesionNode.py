from Helper.classes import AgentClass
from langchain_core.prompts import ChatPromptTemplate
from langchain_groq import ChatGroq
from dotenv import load_dotenv
from Db.connection import SessionLocal
from Db.fetchChunk import fetch_preview_chunks
import json
import os
load_dotenv()


groq_api_key=os.getenv("GROQ_API_KEY")
llm=ChatGroq(groq_api_key=groq_api_key,model="openai/gpt-oss-20b",temperature=0)

prompt="""
You are a content classification assistant.

Your task is to determine whether an article is primarily about technology,
specifically in the domain of AI, Machine Learning, Generative AI, LLMs,
software engineering, computer science, data science, or closely related
technical fields.

You will be given:
1. The article TITLE
2. The FIRST FEW PARAGRAPHS or STARTING CHUNK of the article

Follow these rules STRICTLY:

1. Base your decision ONLY on the provided title and content.
2. Do NOT infer or assume missing information.
3. Do NOT use external knowledge or web searches.
4. Ignore company names unless they are discussed in a technical context.
5. Marketing, policy, business, or opinion articles are NOT technical unless
   they contain clear technical discussion of AI/ML systems, models, methods,
   architectures, or engineering details.

Return your answer in EXACTLY the following JSON format and NOTHING else:

{{
  "is_tech": True | False,
  "confidence": "high" | "medium" | "low",
  "reason": "One short sentence explaining why"
}}

Guidance:
- Set is_tech = true if the article discusses AI models, ML techniques,
  algorithms, training, inference, architectures, prompt engineering,
  evaluation, deployment, system design, or technical research.
- Set is_tech = false if the article is mainly about policy, regulation,
  marketing, announcements, finance, legal matters, or general company news
  without technical depth.

"""
def decesionNode(state:AgentClass):
    articles=state["articles"]
    if not articles:
        return {"selectedArticles":[]}
    
    selectedArticles=[]
    for article in articles:
        chunks=fetch_preview_chunks(SessionLocal(),article["guid"],2)
        if not chunks:
            continue
        
        preview_text = "\n\n".join(chunks)

        promptTempelate=ChatPromptTemplate.from_messages(
            [
                ("system",prompt),
                ("user","title:{title} and preview_text:{preview_text}"),
            ]
        )

        chain=promptTempelate | llm
        result=chain.invoke({"id":article["guid"],"title":article["title"],"preview_text":preview_text})
        parsed=json.loads(result.content)
        if parsed["is_tech"]==True:
            selectedArticles.append(article)
        else:
            continue
    
    return {"selectedArticles":selectedArticles}
        
