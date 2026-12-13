import os
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
from langchain_chroma import Chroma
from langchain_community.document_loaders import WikipediaLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain.tools import tool
from langchain.agents import create_agent
import streamlit as st

if "GOOGLE_API_KEY" not in os.environ:
    os.environ["GOOGLE_API_KEY"] = "<YOUR_GOOGLE_API_KEY>"

model = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash",
    temperature=0,
    max_tokens=None,
    timeout=None,
    max_retries=2,
    # other params...
)

embeddings = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001")

vector_store = Chroma(
    collection_name="example_collection",
    embedding_function=embeddings,
    persist_directory="./chroma_langchain_db",  # Where to save data locally, remove if not necessary
)

docs = WikipediaLoader(query="Game of Thrones", load_max_docs=2).load()

text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=1000,  # chunk size (characters)
    chunk_overlap=200,  # chunk overlap (characters)
    add_start_index=True,  # track index in original document
)
all_splits = text_splitter.split_documents(docs)


document_ids = vector_store.add_documents(documents=all_splits)


@tool(response_format="content_and_artifact")
def retrieve_context(query: str):
    """Retrieve information to help answer a query."""
    retrieved_docs = vector_store.similarity_search(query, k=2)
    serialized = "\n\n".join(
        (f"Source: {doc.metadata}\nContent: {doc.page_content}")
        for doc in retrieved_docs
    )
    return serialized, retrieved_docs



tools = [retrieve_context]
# If desired, specify custom instructions
prompt = (
    "You have access to a tool that retrieves context from a blog post. "
    "Use the tool to help answer user queries."
)
agent = create_agent(model, tools, system_prompt=prompt)

def generate_response(query):
    """Invoke the RAG chain on user input."""
    response = agent.invoke({"messages": [{"role": "user", "content": query}]})
    st.info(response["messages"][-1].content[-1]["text"])

# ----------------------------------------
# 3. Streamlit UI
# ----------------------------------------
st.title("🦜🔗 Quickstart RAG App")

with st.form("my_form"):
    wiki_query = st.text_area(
        "Enter your Wikipedia query:",
        value="Game of Thrones",
    )
    
    text = st.text_area(
        "Enter your question:",
        value="Who is the caster of John Snow character?",
    )
    
    submitted = st.form_submit_button("Submit")
    
    if submitted:
        generate_response(text)
