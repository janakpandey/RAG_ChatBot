import os 
from dotenv import load_dotenv

from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_groq import ChatGroq

load_dotenv()

VECTOR_PATH = "vectorstore"

embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")

llm = ChatGroq(
    model="llama-3.3-70b-versatile",
    temperature=0,
    api_key=os.getenv("GROQ_API_KEY")
)


def create_vectorstore(docs):
    db = FAISS.from_documents(docs, embeddings)
    db.save_local(VECTOR_PATH)
    return db


def load_vectorstore():
    return FAISS.load_local(
        VECTOR_PATH,
        embeddings,
        allow_dangerous_deserialization=True
    )


def get_retriever():
    db = load_vectorstore()
    return db.as_retriever(
        search_type="mmr",
        search_kwargs={"k": 4, "fetch_k": 10}
    )


def ask_question(question: str, history: list = None) -> str:
    # 1. Build a string of the past conversation context if history exists
    chat_history_context = ""
    if history:
        for message in history:
            role = "User" if message["role"] == "user" else "Assistant"
            content = message["content"]
            chat_history_context += f"{role}: {content}\n"
            
    # 2. Extract relevant documents from the vector store based on the latest question
    try:
        retriever = get_retriever()
        docs = retriever.get_relevant_documents(question)
        context = "\n\n".join([doc.page_content for doc in docs])
    except Exception as e:
        print(f"Error retrieving documents: {e}")
        context = "No relevant context found from the documents."

    # 3. Construct the full system prompt combining history, document context, and the new question
    system_prompt = (
        "You are a helpful assistant answering questions. Use the provided document context and chat history to answer.\n"
        "If the answer cannot be found in the document context, use your own general knowledge to provide a helpful answer, "
        "but mention to the user that this information was not explicitly found in the document.\n\n"
        f"--- DOCUMENT CONTEXT ---\n{context}\n\n"
    )
    
    if chat_history_context:
        system_prompt += f"--- CONVERSATIONAL HISTORY ---\n{chat_history_context}\n"
        
    system_prompt += f"--- NEW QUESTION ---\nUser: {question}"

    # 4. Invoke the Groq LLM and explicitly return the answer string
    try:
        response = llm.invoke(system_prompt)
        return response.content
    except Exception as e:
        return f"Error communicating with LLM: {str(e)}"