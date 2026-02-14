import os
from langchain_community.vectorstores import Chroma
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from dotenv import load_dotenv

load_dotenv()
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
PERSIST_DIRECTORY = "./chroma_db"

if not GOOGLE_API_KEY:
    print("Error: GOOGLE_API_KEY not found")
    exit()

print("Initializing embeddings...")
embeddings = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001", google_api_key=GOOGLE_API_KEY, task_type="retrieval_query")

print("Loading vector store...")
if os.path.exists(PERSIST_DIRECTORY):
    vector_store = Chroma(persist_directory=PERSIST_DIRECTORY, embedding_function=embeddings)
    
    query = "Dhenu"
    print(f"Searching for: {query}")
    results = vector_store.similarity_search_with_score(query, k=5)
    
    with open("dhenu_results.txt", "w", encoding="utf-8") as f:
        f.write(f"Search Results for '{query}':\n")
        f.write(f"Found {len(results)} results:\n")
        for i, (doc, score) in enumerate(results):
            source = doc.metadata.get('source', 'Unknown')
            f.write(f"\n--- Result {i+1} (Score: {score:.4f}) ---\n")
            f.write(f"Source: {source}\n")
            content_preview = doc.page_content.replace('\n', ' ')[:500]
            f.write(f"Content Preview: {content_preview}...\n")
    print("Results written to dhenu_results.txt")
else:
    print("Vector store not found.")
