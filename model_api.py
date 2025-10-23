from fastapi import FastAPI,Depends
from pydantic import BaseModel
import helper
import database
import band_caterer_classifier  # ✅ Import Band & Caterer classification module
import uvicorn
import logging
from fastapi.middleware.cors import CORSMiddleware
# ✅ Setup logging
logging.basicConfig(
    filename="app.log",
    format="%(asctime)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins (you can specify a list of allowed domains if needed)
    allow_credentials=True,
    allow_methods=["*"],  # Allow all HTTP methods (GET, POST, PUT, DELETE, etc.)
    allow_headers=["*"],  # Allow all headers
)
async def ensure_categories_loaded():
    if not helper.categories:
        # Load via same shared function
        category_id_map, subcategories = database.load_categories()
        helper.categories = {
            cat_name: subcategories[cat_id]
            for cat_name, cat_id in category_id_map.items()
        }
# ✅ Singleton Model Instance
class ModelSingleton:
    _instance = None

    @classmethod
    def get_instance(cls):
        if cls._instance is None:
            logging.info("Loading Models for the First Time...")
            cls._instance = {
                "aspect_classifier": helper.aspect_classifier
            }
        return cls._instance

# ✅ Request Model
class TextRequest(BaseModel):
    survey_id: int = None
    text: str
    extra_data: dict = None  # ✅ extra_data contains departure_airport, arrival_airport, flight_type

@app.post("/extract_categories")
async def extract_categories(
    request: TextRequest,
    _ = Depends(ensure_categories_loaded)  # Auto-loads if needed
):
    """API 1: Extracts only the categories from the input text."""
    return helper.get_categories(request.text)


@app.post("/analyze_text_only")
async def analyze_text_only(
    request: TextRequest,
    _ = Depends(ensure_categories_loaded)  # Auto-loads if needed
):
    try:
        logging.info(f"Received request for /analyze_text_only: {request}")
        model_instance = ModelSingleton.get_instance()
        text = request.text

        # Process the text without database insertion
        result = helper.detect_aspects_and_sentiment(text)

        response = {
            "message": "Processing completed",
            "result": result
        }
        logging.info(f"✅ Response: {response}")
        return response

    except Exception as e:
        logging.error(f"❌ Error processing request: {e}")
        return {"error": "Internal server error"}

@app.get("/test")
def read_root():
    return {"message": "Hello, FastAPI! This is a GET request."}


# ✅ Run API Server
if __name__ == "__main__":
    uvicorn.run("model_api:app", host="0.0.0.0", port=5001, reload=True)
