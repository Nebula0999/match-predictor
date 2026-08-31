"""
REST API server for the Match Predictor agent.
Exposes the agent as an HTTP endpoint for Cloud Run deployment.
"""

import os
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from dotenv import load_dotenv
from agent import run_agent

load_dotenv()

app = FastAPI(
    title="Match Predictor API",
    description="AI-powered football match outcome prediction using Gemini",
    version="0.1.0"
)


class PredictionRequest(BaseModel):
    """Request model for match prediction."""
    prompt: str


class PredictionResponse(BaseModel):
    """Response model for match prediction."""
    prediction: str


@app.get("/health")
def health_check():
    """Health check endpoint for Cloud Run."""
    return {"status": "healthy"}


@app.post("/predict", response_model=PredictionResponse)
async def predict_match(request: PredictionRequest):
    """
    Get a match prediction from the AI agent.
    
    Args:
        request: PredictionRequest with a prompt describing the match to predict
        
    Returns:
        PredictionResponse with the agent's prediction
    """
    try:
        if not request.prompt or not request.prompt.strip():
            raise HTTPException(status_code=400, detail="Prompt cannot be empty")
        
        # Run the agent and capture output
        prediction = run_agent(request.prompt)
        
        return PredictionResponse(prediction=prediction)
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction failed: {str(e)}")


@app.get("/")
def root():
    """Root endpoint with API documentation."""
    return {
        "message": "Match Predictor API",
        "docs": "/docs",
        "health": "/health",
        "predict": "/predict"
    }


if __name__ == "__main__":
    import uvicorn
    
    port = int(os.getenv("PORT", 8080))
    uvicorn.run(app, host="0.0.0.0", port=port)
