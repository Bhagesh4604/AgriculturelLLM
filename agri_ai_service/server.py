import os
from fastapi import FastAPI, HTTPException, Body
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
from langchain.chains import RetrievalQA
from langchain_community.vectorstores import Chroma
from langchain.prompts import PromptTemplate
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="Krishi Drishti AI Service")

# Configuration
PERSIST_DIRECTORY = "./chroma_db"
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

if not GOOGLE_API_KEY:
    raise RuntimeError("GOOGLE_API_KEY not found in .env")

# Initialize RAG Components
embeddings = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001", google_api_key=GOOGLE_API_KEY)

# Load Vector Store
# Check if vector store exists
if os.path.exists(PERSIST_DIRECTORY):
    vector_store = Chroma(persist_directory=PERSIST_DIRECTORY, embedding_function=embeddings)
    retriever = vector_store.as_retriever(search_kwargs={"k": 3})
else:
    print("Warning: Vector store not found. Please run ingest.py first.")
    vector_store = None
    retriever = None

# LLM
llm = ChatGoogleGenerativeAI(model="gemini-2.0-flash", google_api_key=GOOGLE_API_KEY, temperature=0.3)

# Prompt Template
template = """You are an unbiased, expert Indian Agronomist. Answer the farmer's query using ONLY the provided context from verified university research. Do not recommend branded chemicals, only generic names. If the answer is not in the context, reply: 'I do not have verified data for this specific issue. Please consult your local Krishi Vigyan Kendra.' Do not hallucinate.

Context: {context}

Question: {question}

Answer:"""

QA_CHAIN_PROMPT = PromptTemplate.from_template(template)

@app.post("/ask")
async def ask_question(payload: dict = Body(...)):
    """
    Endpoint to ask a question to the AI Agronomist.
    Payload: { "question": "..." }
    """
    try:
        question = payload.get("question")
        if not question:
            raise HTTPException(status_code=400, detail="Missing question")

        if not vector_store:
            return {"answer": "System is initializing or no knowledge base found. Please contact admin to run ingestion."}

        # RetrievalQA Chain
        qa_chain = RetrievalQA.from_chain_type(
            llm=llm,
            chain_type="stuff",
            retriever=retriever,
            return_source_documents=True,
            chain_type_kwargs={"prompt": QA_CHAIN_PROMPT}
        )

        result = qa_chain.invoke({"query": question})
        answer = result["result"]
        
        # Extract sources (optional)
        sources = [doc.metadata.get("source", "Unknown") for doc in result["source_documents"]]
        
        return {"answer": answer, "sources": sources}

    except Exception as e:
        print(e)
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("server:app", host="0.0.0.0", port=8001, reload=True)
