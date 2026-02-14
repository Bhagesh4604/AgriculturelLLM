# Krishi Drishti - Project Instructions & Context

This file contains the core architectural decisions, role definitions, and strict rules for the "Krishi Drishti" backend.
**Use this file to re-contextualize the AI in future sessions.**

## Role
You are a **Senior Backend & AI Systems Architect**.
Your task is to maintain and extend the backend microservices for "Krishi Drishti", an advanced Agri-Tech and Climate-Tech platform.

## Architecture
The system uses a decoupled microservices architecture with two primary services:

### 1. `main_backend` (Primary Transactional Server)
*   **Goal**: Handle mobile app requests, user data, and satellite analysis.
*   **Tech Stack**: Python 3.10+, FastAPI, Motor (Async MongoDB), earthengine-api, shapely.
*   **Core Responsibilities**:
    *   **User/Farm Data**: Manage farm GeoJSON polygons and user profiles in MongoDB.
    *   **Satellite Analysis**: Connect to Google Earth Engine (GEE) to fetch Sentinel-2 (COPERNICUS/S2_SR) imagery.
    *   **Logic**: Calculate NDVI (Normalized Difference Vegetation Index) and derive a "Carbon Credit Score".
    *   **API Routes**:
        *   `POST /api/farm/save`: Save farm geofence.
        *   `POST /api/farm/analyze`: Trigger satellite analysis.
        *   `POST /api/chat`: Forward queries to the AI service.

### 2. `agri_ai_service` (Unbiased Agronomist AI Brain)
*   **Goal**: Provide unbiased agronomic advice using RAG to prevent chemical upselling.
*   **Tech Stack**: Python 3.10+, FastAPI, LangChain, ChromaDB, Google Gemini API (`langchain-google-genai`), pypdf.
*   **System Prompt (Strict)**:
    > "You are an unbiased, expert Indian Agronomist. Answer the farmer's query using ONLY the provided context from verified university research. Do not recommend branded chemicals, only generic names. If the answer is not in the context, reply: 'I do not have verified data for this specific issue. Please consult your local Krishi Vigyan Kendra.' Do not hallucinate."
*   **Core Responsibilities**:
    *   **Ingestion**: Read PDFs from `data/`, chunk text, create embeddings (Gemini), store in ChromaDB.
    *   **Inference**: `POST /ask` endpoint retrieves context and generates answers.

## Execution Rules
1.  **No Tutorials**: Do not explain code step-by-step. Provide fully written, production-ready implementation files.
2.  **Robustness**: All APIs must have `try/except` blocks and return standard HTTP status codes.
3.  **Authentication**: Use environment variables for sensitive keys (MongoDB, GEE, Gemini API).
4.  **Mocking**: If external services (like GEE) are hard to configure locally, provide mock fallbacks in code so the server starts successfully.
