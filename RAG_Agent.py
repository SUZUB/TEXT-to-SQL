from langgraph.graph import StateGraph ,END,START
from typing import TypedDict, Annotated, Sequence,List,Union
from langchain_core.messages import BaseMessage, SystemMessage, HumanMessage, ToolMessage ,AIMessage
from dotenv import load_dotenv
import os
from langchain_core.tools import tool   
from operator import add as add_messages
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_community.document_loaders import PyPDFLoader
from langchain_chroma import Chroma
import sys

load_dotenv()

# extract all the elements from student table 

# Initialize Gemini Model 
llm = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash", 
    google_api_key=os.getenv("GOOGLE_API_KEY")
)

# Initialize Gemini Embeddings 
embeddings = GoogleGenerativeAIEmbeddings(
    model="models/text-embedding-004"
)

class AgentState(TypedDict):
    messages: Annotated[List[BaseMessage], add_messages]

# def req_to_code(state):
#     # Defining What I Am & What I Want
#     identity = "You are a Database Manager."
#     objective = (
#         "Convert user instructions into valid PostgreSQL queries. "
#         "If the user wants to check data, use SELECT."
#         "Return ONLY the SQL code."
#     )
#     system_prompt = SystemMessage(content=f"{identity} {objective}")

#     # Combine identity with the user's natural language input
#     messages = [system_prompt] + state["messages"]
#     response = llm.invoke(messages)
#     print(f"\nAI Response:\n{response.content}")
    
#     return {"messages": [response]}


def req_to_code(state: AgentState):
    identity = "You are a Database Manager."
    objective = (
        "Convert user instructions into valid PostgreSQL queries. "
        "If the user wants to check data, use SELECT. "
        "Return ONLY the SQL code."
    )
    
    # Get the last message from the user
    user_input = state['messages'][-1].content
    full_prompt = f"{identity}\n{objective}\n\nUser Request: {user_input}"
    
    # 1. CALL THE LLM (not the agent!)
    response = llm.invoke([HumanMessage(content=full_prompt)])
    
    # 2. PRINT FOR DEBUGGING
    print(f"\nAI Generated SQL:\n{response.content}")
    
    # 3. RETURN THE NEW MESSAGE
    return {"messages": [response]}
    
# def code_to_modifying(state):
#     identity = "You are a Database Manager specializing in SQL execution."
    
#     # Refining the objective for precision
#     objective = (
#         "Your task is to convert the user's request into a single, valid SQL query. "
#         "If the request is a modification (INSERT, UPDATE, DELETE), ensure it follows standard SQL syntax. "
#         "Return ONLY the SQL code block. No explanations, no markdown, just the query."
#     )
    
#     system_prompt = SystemMessage(content=f"{identity} {objective}")

#     # Combine instructions with conversation history
#     messages = [system_prompt] + state["messages"]
#     response = llm.invoke(messages)
    
#     # Adding the response to the message list in the state
#     return {"messages": [response]}


def should_continue(state: AgentState):
    if state.get("is_complete"):
        return END
    return "code_to_modifying"


graph = StateGraph(AgentState)
graph.add_node("req_to_code", req_to_code)
# graph.add_node("code_to_modifying", code_to_modifying)
graph.add_edge(START, "req_to_code")
# graph.add_edge("code_to_modifying", "req_to_code")
# graph.add_conditional_edges(
#     "req_to_code",
#     should_continue,
#     {
#         "code_to_modifying": "code_to_modifying",
#         END: END
#     }
# )
graph.add_edge("req_to_code",END)
agent = graph.compile()

while True:
    print("\n--- System Menu ---")
    print("1. Entry Query")
    print("2. Check Database")
    print("3. Exit")
    choice = input("Select an option : ")

    if choice == '1':
        query = input("Enter your query: ")
        messages = [HumanMessage(content=query)] # converts back to a HumanMessage type
        result = agent.invoke({"messages": messages})
    elif choice == '2':
        print("Accessing database... No records found.")
    elif choice == '3':
        print("Exiting system.")
        break 
    else:
        print("Invalid selection. Please try again.")