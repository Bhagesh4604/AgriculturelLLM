import importlib.metadata
try:
    print(f"langchain: {importlib.metadata.version('langchain')}")
    print(f"langchain-core: {importlib.metadata.version('langchain_core')}")
    print(f"langchain-community: {importlib.metadata.version('langchain_community')}")
    print(f"langchain-google-genai: {importlib.metadata.version('langchain_google_genai')}")
except Exception as e:
    print(e)
