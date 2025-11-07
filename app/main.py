from dotenv import load_dotenv

load_dotenv()

from fastapi import FastAPI
from app.api.endpoints import router as api_router
import uvicorn
import logging


# Configure basic logging
logging.basicConfig(level=logging.INFO)

app = FastAPI(
    title="Hospital AI LLM Service",
    description="Service to process VAPI transcripts, query hospital DB, and return responses.",
    version="1.0.0"
)
# Include all the API endpoints from app/api/endpoints.py
app.include_router(api_router, prefix="/api")

@app.get("/")
async def root():
    """Root endpoint for basic check."""
    return {"status": "Hospital AI LLM Service is running"}

@app.get("/health")
async def health_check():
    """Health check endpoint for monitoring."""
    return {"status": "healthy", "service": "llm-service"}

if __name__ == "__main__":
    uvicorn.run("app.main:app", host="0.0.0.0", port=8001, reload=True)