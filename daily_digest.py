from langgraph.graph import START,END,StateGraph
from Helper.classes import AgentClass
from Nodes.entropicNode import entropicNode
from Nodes.youTubeNode import youTubeNode
from Nodes.decesionNode import decesionNode
from Nodes.digestNode import digestNode
from Nodes.rankingNode import rankingNode
from Nodes.emailNode import emailNode
from Nodes.openAiNode import openAiNode
from dotenv import load_dotenv
from Db.deleteData import delete_all_data


import os
load_dotenv()

LANGCHAIN_API_KEY=os.getenv("LANGCHAIN_API_KEY")
LANGCHAIN_TRACING_V2=os.getenv("LANGCHAIN_TRACING_V2")
LANGCHAIN_PROJECT=os.getenv("LANGCHAIN_PROJECT")

def decide_router(state: dict) -> str:
    """
    Routing logic after DecideNode.
    """
    if not state["selectedArticles"]:
        return "END"
    return "DIGEST"


graph_builder = StateGraph(AgentClass)
#nodes
graph_builder.add_node("entropic",entropicNode)
graph_builder.add_node("youTube",youTubeNode)
graph_builder.add_node("decesion",decesionNode)
graph_builder.add_node("digest",digestNode)
graph_builder.add_node("ranking",rankingNode)
graph_builder.add_node("email",emailNode)
graph_builder.add_node("openAi",openAiNode)
#edges
graph_builder.add_edge(START, "entropic")
graph_builder.add_edge(START, "youTube")
graph_builder.add_edge(START,"openAi")
graph_builder.add_edge("entropic", "decesion")
graph_builder.add_edge("youTube", "decesion")
graph_builder.add_conditional_edges(
    "decesion",
    decide_router,
    {
        "DIGEST": "digest",
        "END": END,
    }
)
graph_builder.add_edge("digest", "ranking")
graph_builder.add_edge("ranking", "email")
graph_builder.add_edge("email", END)

def daily_news_digest_graph(hours:int=24,top_n:int=5):

    graph=graph_builder.compile()
    initial_state:AgentClass={
        "hours":hours,
        "top_n":top_n,
        "articles":[],
        "selectedArticles" :[],
        "digests":[],
        "digest_ranking":[]
    }
    final_state = None
    for state in graph.stream(initial_state, stream_mode="values"):
        final_state = state
    
    delete_all_data() #This is for delete all data from DB so that we can start fresh and Db is also light

    print(final_state["articles"])
    print("------------------------------------------------------------")
    print(final_state["selectedArticles"])
    print("------------------------------------------------------------")
    print(final_state["digests"])
    print("------------------------------------------------------------")
    print(final_state["digest_ranking"])

    return final_state

if __name__=="__main__":
    daily_news_digest_graph(hours=96,top_n=5)