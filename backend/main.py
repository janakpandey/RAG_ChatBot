from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import os
from fastapi.responses import StreamingResponse 
import asyncio
from database import ChatDatabase
from pydantic import BaseModel

from utils import load_pdf, split_docs
from rag import create_vectorstore, ask_question

app = FastAPI()

# Allowed CORS origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True, # Added for stability with various frontends
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

# Initialize database management
db = ChatDatabase()

class ChatMessageRequest(BaseModel):
    thread_id : str
    message: str


@app.get("/")
def home():
    return {"message": "RAG backend is running"}


# Changed to 'def' so FastAPI handles the synchronous file-writing in a thread pool safely
@app.post("/upload-pdf")
def upload_pdf(file: UploadFile = File(...)):
    # Security fix: Sanitize filename to prevent directory traversal attacks
    safe_filename = os.path.basename(file.filename)
    file_path = os.path.join(UPLOAD_DIR, safe_filename)

    try:
        # Read file safely
        with open(file_path, "wb") as f:
            f.write(file.file.read())  # Read directly from streaming file object
            
        docs = load_pdf(file_path)
        chunks = split_docs(docs)
        create_vectorstore(chunks)

        return {
            "message": "PDF processed successfully",
            "chunks": len(chunks)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing file: {str(e)}")


@app.post("/chat")
async def chat(payload: ChatMessageRequest):

    thread_id = payload.thread_id
    question = payload.message

    try:

        # Save user message
        db.save_message(
            thread_id,
            "user",
            question
        )

        # Load conversation history
        db_history = db.get_thread_history(
            thread_id
        )

        async def response_generator():

            try:

                print("\n========== DEBUG ==========")
                print("THREAD ID:", thread_id)
                print("QUESTION:", question)
                print("HISTORY:", db_history)

                try:

                    full_answer = ask_question(
                        question,
                        history=db_history
                    )

                    print("ANSWER:", full_answer)

                except Exception:

                    import traceback

                    print(
                        "\n===== ask_question ERROR ====="
                    )

                    traceback.print_exc()

                    raise

                if full_answer is None:

                    full_answer = (
                        "I apologize, but I couldn't generate an answer."
                    )

                else:

                    full_answer = str(
                        full_answer
                    )

                # Save assistant answer
                db.save_message(
                    thread_id,
                    "assistant",
                    full_answer
                )

                words = full_answer.split(" ")

                for i, word in enumerate(words):

                    space = (
                        " "
                        if i < len(words) - 1
                        else ""
                    )

                    yield f"{word}{space}"

                    await asyncio.sleep(0.02)

            except Exception as e:

                import traceback

                print(
                    "\n===== STREAMING ERROR ====="
                )

                traceback.print_exc()

                yield (
                    f"\n[Error during streaming: {str(e)}]"
                )

        return StreamingResponse(
            response_generator(),
            media_type="text/plain"
        )

    except Exception as e:

        import traceback

        print(
            "\n===== CHAT ENDPOINT ERROR ====="
        )

        traceback.print_exc()

        raise HTTPException(
            status_code=500,
            detail=f"Error initializing answer stream: {str(e)}"
        )


# Endpoint to fetch history so Streamlit can restore older threads
@app.get("/history/{thread_id}")
def get_chat_history(thread_id: str):
    try:
        history = db.get_thread_history(thread_id)
        return {"history": history}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching history: {str(e)}")



@app.post("/thread/{thread_id}")
def create_thread(thread_id: str):
    try:
        db.create_thread(thread_id)
        return {"status": "success"}
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


@app.get("/threads")
def get_threads():
    try:
        return {
            "threads": db.get_all_threads()
        }
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )



@app.delete("/thread/{thread_id}")
def delete_thread(thread_id: str):

    try:

        db.delete_thread(thread_id)

        return {
            "message": "Thread deleted"
        }

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )

# ADD THIS AT THE VERY BOTTOM OF main.py
if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "main:app", 
        host="127.0.0.1", 
        port=8000, 
        reload=True
    )