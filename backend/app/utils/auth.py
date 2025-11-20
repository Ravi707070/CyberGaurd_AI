import os
from fastapi import HTTPException, Header
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

API_KEY = os.getenv("API_KEY")

def verify_api_key(x_api_key: str = Header(None)):
    """Verify that the incoming request has a valid API key."""
    
    # 🧠 Debug print — to check both expected and received values
    print(f"Expected: {API_KEY}, Received: {x_api_key}")
    
    if not x_api_key or x_api_key.strip() != API_KEY:
        raise HTTPException(status_code=401, detail="Unauthorized")
    
    return True
