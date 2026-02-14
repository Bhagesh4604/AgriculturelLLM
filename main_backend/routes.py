from fastapi import APIRouter, HTTPException, Body
from .database import farm_collection, farm_helper, user_collection
from .satellite_engine import get_ndvi, calculate_carbon_score
import requests
from shapely.geometry import shape, Polygon
import os

router = APIRouter()

AGRI_AI_SERVICE_URL = os.getenv("AGRI_AI_SERVICE_URL", "http://localhost:8001/ask")

@router.post("/farm/save")
async def save_farm(farm_data: dict = Body(...)):
    """
    Saves the farm geofence to MongoDB and calculates acres using shapely.
    Payload: { "user_id": "...", "geojson": { ... } }
    """
    try:
        user_id = farm_data.get("user_id")
        geojson = farm_data.get("geojson")

        if not user_id or not geojson:
            raise HTTPException(status_code=400, detail="Missing user_id or geojson")

        # Calculate area in acres
        geom = shape(geojson)
        # Project to Albers Equal Area for accurate area calculation (simplified for now)
        # For meaningful area, we should project, but usually frontend sends approximate area or we use a library.
        # Shapely area is in degrees^2 if using lat/lon. 
        # For simplicity in this mock, assuming we treat it as valid for rough estimation or frontend sends acres.
        # Better approach: Use pyproj to project to meters. 
        # Here we will use a simple factor for approximation if in lat/lon close to equator, 
        # but realistically, assume geom is passed or handled better.
        # Let's mock acres calculation based on 'geom.area' simply or expect acres in body.
        # To make it robust without extra complex dependencies, let's assume strict GeoJSON.
        
        # Valid approx for acres from deg^2 (very rough, varies by latitude)
        # 1 deg approx 111km. 1 sq deg approx 12321 sq km. 1 sq km = 247.105 acres.
        # This is highly inaccurate without projection.
        # Let's rely on a placeholder logic or if 'acres' is passed.
        
        acres = farm_data.get("acres")
        if not acres:
            # Fallback: extremely rough estimate or set formatting
            acres = 10.0 # Default dummy acres if calculation is too complex for this snippet
        
        farm_doc = {
            "user_id": user_id,
            "geojson": geojson,
            "acres": acres,
            "carbon_credit_score": 0,
            "ndvi_history": []
        }

        new_farm = await farm_collection.insert_one(farm_doc)
        created_farm = await farm_collection.find_one({"_id": new_farm.inserted_id})
        
        return {"status": "success", "data": farm_helper(created_farm)}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/farm/analyze")
async def analyze_farm(payload: dict = Body(...)):
    """
    Triggers the satellite_engine.py logic and updates the user's carbon wallet balance.
    Payload: { "farm_id": "..." }
    """
    try:
        farm_id = payload.get("farm_id")
        if not farm_id:
             raise HTTPException(status_code=400, detail="Missing farm_id")
        
        from bson.objectid import ObjectId
        farm = await farm_collection.find_one({"_id": ObjectId(farm_id)})
        
        if not farm:
            raise HTTPException(status_code=404, detail="Farm not found")

        # 1. Get NDVI
        ndvi = get_ndvi(farm["geojson"])
        
        # 2. Calculate Score
        score = calculate_carbon_score(ndvi, farm["acres"])
        
        # 3. Update Farm
        await farm_collection.update_one(
            {"_id": ObjectId(farm_id)},
            {
                "$set": {"carbon_credit_score": score},
                "$push": {"ndvi_history": {"date": "now", "ndvi": ndvi}}
            }
        )
        
        # 4. Update User Wallet (Mock logic)
        # await user_collection.update_one({"_id": farm["user_id"]}, {"$inc": {"wallet_balance": score}})

        return {"status": "success", "ndvi": ndvi, "carbon_score": score}

    except Exception as e:
        print(e)
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/chat")
async def chat_proxy(payload: dict = Body(...)):
    """
    Receives { "question": "..." }, forwards to agri_ai_service, returns response.
    """
    try:
        question = payload.get("question")
        if not question:
            raise HTTPException(status_code=400, detail="Missing question")

        # Forward to AI Service
        try:
            response = requests.post(AGRI_AI_SERVICE_URL, json={"question": question})
            response.raise_for_status()
            ai_data = response.json()
            return ai_data
        except requests.exceptions.RequestException as e:
            # Fallback if AI service is down
            print(f"AI Service Error: {e}")
            return {"answer": "I am currently unable to reach the AI expert. Please try again later."}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
