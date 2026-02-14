import os
from langchain_community.document_loaders import PyPDFLoader, CSVLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_community.vectorstores import Chroma
from dotenv import load_dotenv

load_dotenv()

# Configuration
DATA_DIR = "./data"
PERSIST_DIRECTORY = "./chroma_db"
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

if not GOOGLE_API_KEY:
    print("Error: GOOGLE_API_KEY not found in .env")
    exit(1)

def ingest_docs():
    """
    Reads PDFs and CSVs from data/ directory, chunks them, and stores embeddings in ChromaDB.
    """
    documents = []
    
    # ensure data directory exists
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)
        print(f"Created {DATA_DIR} directory. Please add PDF/CSV files there.")
        return

    for file in os.listdir(DATA_DIR):
        file_path = os.path.join(DATA_DIR, file)
        
        if file.endswith(".pdf"):
            loader = PyPDFLoader(file_path)
            documents.extend(loader.load())
            print(f"Loaded PDF: {file}")
            
        elif file.endswith(".csv"):
            loader = CSVLoader(file_path)
            documents.extend(loader.load())
            print(f"Loaded CSV: {file}")

    if not documents:
        print("No documents found to ingest.")
        return

    # Split text
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    texts = text_splitter.split_documents(documents)
    print(f"Split into {len(texts)} chunks.")

    # Create Embeddings
    # Create Embeddings with task_type="retrieval_document" for better performance and explicit task definition
    embeddings = GoogleGenerativeAIEmbeddings(
        model="models/gemini-embedding-001", 
        google_api_key=GOOGLE_API_KEY,
        task_type="retrieval_document"
    )

    # Helper function to embed with retry
    import time
    from google.api_core import exceptions

    def embed_with_retry(texts, batch_size=10):
        total_texts = len(texts)
        for i in range(0, total_texts, batch_size):
            batch = texts[i : i + batch_size]
            print(f"Processing batch {i // batch_size + 1}/{(total_texts + batch_size - 1) // batch_size}...")
            
            retries = 0
            while retries < 5:
                try:
                    Chroma.from_documents(batch, embeddings, persist_directory=PERSIST_DIRECTORY)
                    break
                except Exception as e:
                    if "429" in str(e) or "RESOURCE_EXHAUSTED" in str(e):
                        wait_time = 2 ** retries * 5  # Exponential backoff: 5, 10, 20, 40, 80 seconds
                        print(f"Rate limit hit. Waiting {wait_time} seconds before retrying...")
                        time.sleep(wait_time)
                        retries += 1
                    else:
                        print(f"Error embedding batch: {e}")
                        raise e
            else:
                 print("Max retries exceeded for batch.")

    # Store in Chroma in batches
    embed_with_retry(texts)
    
    print(f"Ingestion complete. Vector store saved to {PERSIST_DIRECTORY}")

if __name__ == "__main__":
    ingest_docs()
