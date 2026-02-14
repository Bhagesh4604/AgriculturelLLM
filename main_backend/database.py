import os
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv

load_dotenv()

# MongoDB Connection String (Replace with your actual connection string)
MONGO_DETAILS = os.getenv("MONGO_DETAILS", "mongodb://localhost:27017")

client = AsyncIOMotorClient(MONGO_DETAILS)

database = client.krishi_drishti

# Collections
farm_collection = database.get_collection("farms")
user_collection = database.get_collection("users")

# Helper function to parse MongoDB ID
def farm_helper(farm) -> dict:
    return {
        "id": str(farm["_id"]),
        "user_id": farm["user_id"],
        "geojson": farm["geojson"],
        "acres": farm["acres"],
        "carbon_credit_score": farm.get("carbon_credit_score"),
        "ndvi_history": farm.get("ndvi_history"),
    }
