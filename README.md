# 📄 RAG PDF Chatbot

A Retrieval-Augmented Generation (RAG) chatbot built with FastAPI, Streamlit, LangChain, FAISS, and Google Gemini. The application allows users to upload PDF documents, ask questions about their content, and receive context-aware answers generated using a Large Language Model (LLM).

## 🚀 Features

* Upload and process PDF documents
* Extract and chunk PDF content
* Create vector embeddings using Google Gemini Embeddings
* Store embeddings in a FAISS vector database
* Ask questions about uploaded PDFs
* Context-aware responses using Retrieval-Augmented Generation (RAG)
* Real-time streaming responses
* Persistent chat history using SQLite
* Multiple conversation threads
* Create, switch, and delete chat threads
* Modern Streamlit user interface

---

## 🏗️ Architecture

```text
PDF Upload
     │
     ▼
PDF Loader
     │
     ▼
Text Chunking
     │
     ▼
Gemini Embeddings
     │
     ▼
FAISS Vector Store
     │
     ▼
Retriever
     │
     ▼
Gemini LLM
     │
     ▼
Generated Answer
```

---

## 🛠️ Tech Stack

### Frontend

* Streamlit

### Backend

* FastAPI
* Uvicorn

### AI & RAG

* LangChain
* Google Gemini
* Google Generative AI Embeddings
* FAISS

### Database

* SQLite

### Other Libraries

* Requests
* Pydantic
* PyPDF

---

## 📂 Project Structure

```text
project/
│
├── frontend.py
├── main.py
├── database.py
├── rag.py
├── utils.py
├── requirements.txt
├── .env
├── .gitignore
│
├── uploads/
│
└── chat_history.db
```

---

## ⚙️ Installation

### 1. Clone Repository

```bash
git clone https://github.com/your-username/rag-pdf-chatbot.git
cd rag-pdf-chatbot
```

### 2. Create Virtual Environment

```bash
python -m venv .venv
```

### 3. Activate Virtual Environment

Windows:

```bash
.venv\Scripts\activate
```

Mac/Linux:

```bash
source .venv/bin/activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure Environment Variables

Create a `.env` file:

```env
GOOGLE_API_KEY=your_google_api_key
```

---

## ▶️ Running the Application

### Start FastAPI Backend

```bash
uvicorn main:app --reload
```

Backend:

```text
http://127.0.0.1:8000
```

API Docs:

```text
http://127.0.0.1:8000/docs
```

### Start Streamlit Frontend

```bash
streamlit run frontend.py
```

Frontend:

```text
http://localhost:8501
```

---

## 💬 How to Use

1. Launch the backend and frontend.
2. Upload a PDF document.
3. Click **Process PDF**.
4. Create a new chat or continue an existing thread.
5. Ask questions related to the uploaded PDF.
6. Receive context-aware answers generated using Gemini and retrieved document chunks.
7. Access previous conversations from the sidebar.
8. Delete conversations using the trash button.

---

## 🗄️ Database Design

### Threads Table

```sql
CREATE TABLE threads (
    thread_id TEXT PRIMARY KEY,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
```

### Messages Table

```sql
CREATE TABLE messages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    thread_id TEXT NOT NULL,
    role TEXT,
    content TEXT,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
);
```

---

## 🔄 Chat Features

* Persistent chat history
* Multi-thread conversations
* Thread switching
* Thread deletion
* SQLite storage
* Streaming AI responses

---

## 📌 Future Improvements

* Chat titles instead of UUIDs
* PostgreSQL integration
* User authentication
* Multi-PDF support
* Cloud storage for uploaded files
* Conversation search
* Thread renaming
* Docker deployment
* Render deployment

---

## 🤝 Contributing

Contributions, issues, and feature requests are welcome.

Feel free to fork the repository and submit a pull request.

---

## 📜 License

This project is licensed under the MIT License.

---

## 👨‍💻 Author

Developed as a Retrieval-Augmented Generation (RAG) PDF Chatbot project using FastAPI, Streamlit, LangChain, FAISS, SQLite, and Google Gemini.
