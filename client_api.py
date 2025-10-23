from fastapi import FastAPI, UploadFile, File, HTTPException
import pandas as pd
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
import requests
import process_surveys
import io
import os
import uvicorn

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins (you can specify a list of allowed domains if needed)
    allow_credentials=True,
    allow_methods=["*"],  # Allow all HTTP methods (GET, POST, PUT, DELETE, etc.)
    allow_headers=["*"],  # Allow all headers
)
CATEGORY_API_URL = "http://localhost:5001/extract_categories"
TEXT_ONLY_API_URL = "http://localhost:5001/analyze_text_only"


import logging

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)
@app.post("/process_excel")
async def process_excel():
    try:
        process_surveys.process_pending_surveys()  # This function should process data from survey_mf
        return {"message": "done"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error triggering processing: {str(e)}")
        
class TextRequest(BaseModel):
    text: str

# ✅ Fix API to Accept JSON Body Instead of Query Parameters
# ✅ Fix API to Accept JSON Body Instead of Query Parameters
@app.post("/process_text")
async def process_text(request: TextRequest):
    try:
        response = requests.post(
            TEXT_ONLY_API_URL,
            json={"text": request.text}
        )
        response.raise_for_status()
        data = response.json()

        # Modify the response to match the required structure
        if "result" in data:
            result = []
            for category, value in data["result"].items():
                result.append({
                    "Category": category,
                    "subcategory": value["subcategory"],
                    "sentiment": value["sentiment"],
                    "sentiment_score": value["sentiment_score"]
                })
            data["result"] = result

        return data

    except requests.exceptions.RequestException as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error communicating with Model API: {str(e)}"
        )
    except ValueError:
        raise HTTPException(
            status_code=500,
            detail="Invalid response format from Model API"
        )
# ✅ Fix API to Accept JSON Body Instead of Query Parameters
@app.post("/process_category")
async def process_category(request: TextRequest):
    """Process and return categories and sentiment labels in the desired format."""
    try:
        response = requests.post(
            CATEGORY_API_URL ,  # Replace with your actual URL
            json={"text": request.text}
        )
        response.raise_for_status()  # If the request to the model fails
        data = response.json()

        # Convert the dictionary to the desired list format
        result = [{"category": category, "sentiment_label": sentiment} for category, sentiment in data.items()]

        return result

    except requests.exceptions.RequestException as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error communicating with Category API: {str(e)}"
        )
    except ValueError:
        raise HTTPException(
            status_code=500,
            detail="Invalid response format from Category API"
        )
@app.get("/test")
def read_root():
    return {"message": "Hello, FastAPI! This is a GET request."}



# ✅ Run API Server
if __name__ == "__main__":
    uvicorn.run("client_api:app", host="0.0.0.0", port=8000, reload=True)
