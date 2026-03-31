from dotenv import load_dotenv
from langchain_groq import ChatGroq
import os
load_dotenv()


def getLLM():
    llm=ChatGroq(groq_api_key=os.getenv("GROQ_API_KEY"),model="openai/gpt-oss-120b",temperature=0)
    return llm