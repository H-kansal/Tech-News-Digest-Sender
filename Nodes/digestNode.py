from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate,PromptTemplate
from Helper.classes import AgentClass,FinalDigestOutput
from Db.connection import SessionLocal
from Db.fetchChunk import fetch_all_chunks_for_digest
from Db.models import Content
from Db.insertSummary import store_content_summary
from langsmith import traceable
from dotenv import load_dotenv
import time
import os
import json
import asyncio
load_dotenv()

from Helper.LLM import getLLM
llm=getLLM()
chunk_summary_prompt="""

You are an AI assistant summarizing part of an AI-related article.

Summarize the following text chunk clearly and concisely.
Focus on:
- What is being announced or discussed
- Key technical or policy details
- Why it matters

TEXT:
{chunk}

Return a concise paragraph.
"""

final_summary_prompt="""
You are an AI editor creating a final unified digest for a single article or video.

You will be given MULTIPLE PARTIAL SUMMARIES, each generated from different
chunks of the SAME source content.

Your task is to:
1. Combine all partial summaries into ONE coherent, well-structured digest.
2. Remove repetition and redundant phrasing.
3. Preserve all important technical facts and insights.
4. Maintain logical flow from problem → approach → outcome.
5. Do NOT introduce new information.
6. Do NOT speculate or add opinions.

IMPORTANT RULES:
- Use ONLY the information present in the provided summaries.
- If different summaries mention similar points, merge them cleanly.
- If summaries partially overlap, consolidate rather than repeat.
- If some summaries add unique details, include them.

chunks_summaries:
{chunks_summaries}
"""

@traceable(name="digestNode")
def digestNode(state:AgentClass):
    selected_articles=state['selectedArticles']

    chunkPromptTempelate=PromptTemplate.from_template(
        chunk_summary_prompt
    )

    finalPromptTempelate=PromptTemplate.from_template(
        final_summary_prompt
    )
    structureChain=llm.with_structured_output(FinalDigestOutput)
    
    chunkChain=chunkPromptTempelate | llm
    finalChain=finalPromptTempelate | structureChain

    digests=[]
    db=SessionLocal()
    for article in selected_articles:
        # Resolve Content.id from the article's GUID before fetching chunks
        content = db.query(Content).filter(Content.guid == article["guid"]).first()
        if not content:
            print("digest: no content found for guid", article.get("guid"))
            continue

        chunks = fetch_all_chunks_for_digest(db, content.id)
        print("digest", len(chunks))
        chunk_summaries=[]
        for idx, chunk in enumerate(chunks, start=1):
            result=chunkChain.invoke({"chunk":chunk})
            chunk_summaries.append(f"{idx}. {result.content.strip()}")
            time.sleep(2)
        
        if not chunk_summaries:
            continue
        joined_chunk_summaries = "\n".join(chunk_summaries)

        # result=finalChain.invoke({"chunks_summaries":joined_chunk_summaries})
        # store_content_summary(article["guid"],result.summary,result.key_points)

        result = finalChain.invoke({"chunks_summaries": joined_chunk_summaries})
        time.sleep(2)
        store_content_summary(
            article["guid"],
            result.summary,
            result.key_points
        )
        
        digests.append(
            {
                "articleId":article["guid"],
                "digest":result.key_points,
                "source":article["source"],
                "published_at":article["published_at"]
            }
        )

    return {"digests":digests}




# # Limit concurrent Groq calls
# semaphore = asyncio.Semaphore(3)   # change 3 based on rate limit

# async def digestNode(state: AgentClass):

#     selected_articles = state['selectedArticles']

#     chunkPromptTempelate = PromptTemplate.from_template(
#         chunk_summary_prompt
#     )

#     finalPromptTempelate = PromptTemplate.from_template(
#         final_summary_prompt
#     )

#     llm = ChatGroq(
#         groq_api_key=groq_api_key,
#         model="openai/gpt-oss-20b",
#         temperature=0
#     )

#     structureChain = llm.with_structured_output(FinalDigestOutput)

#     chunkChain = chunkPromptTempelate | llm
#     finalChain = finalPromptTempelate | structureChain

#     digests = []
#     db = SessionLocal()
#     async def summarize_chunk(idx, chunk):
#         async with semaphore:
#             result = await chunkChain.ainvoke({"chunk": chunk})
#             return f"{idx}. {result.content.strip()}"

#     for article in selected_articles:

#         content = db.query(Content).filter(Content.guid == article["guid"]).first()
#         if not content:
#             print("digest: no content found for guid", article.get("guid"))
#             continue

#         chunks = fetch_all_chunks_for_digest(db, content.id)
#         print("digest", len(chunks))

#         if not chunks:
#             continue

#         # Create async tasks for chunks
#         tasks = [
#             summarize_chunk(idx, chunk)
#             for idx, chunk in enumerate(chunks, start=1)
#         ]

#         # Controlled parallel execution
#         chunk_summaries = await asyncio.gather(*tasks)

#         joined_chunk_summaries = "\n".join(chunk_summaries)

#         # Final summary (also protected by semaphore)
#         async with semaphore:
#             result = await finalChain.ainvoke(
#                 {"chunks_summaries": joined_chunk_summaries}
#             )

#         store_content_summary(
#             article["guid"],
#             result.summary,
#             result.key_points
#         )

#         digests.append(
#             {
#                 "articleId": article["guid"],
#                 "digest": result.key_points,
#                 "source": article["source"],
#                 "published_at": article["published_at"]
#             }
#         )

#     db.close()
#     return {"digests": digests}
