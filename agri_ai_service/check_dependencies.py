import sys
try:
    import langchain
    print(f"langchain version: {langchain.__version__}")
    import langchain.chains
    print("langchain.chains imported successfully")
    from langchain.chains import RetrievalQA
    print("RetrievalQA imported successfully")
    
    import langchain_google_genai
    print(f"langchain_google_genai imported successfully. Version: {langchain_google_genai.__version__}")
    from langchain_google_genai import ChatGoogleGenerativeAI
    print("ChatGoogleGenerativeAI imported successfully")
    
    from langchain_core import memory
    print("langchain_core.memory imported successfully")
except ImportError as e:
    print(f"ImportError: {e}")
except Exception as e:
    print(f"Error: {e}")

print(f"Python executable: {sys.executable}")
