import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
from match_predictor import get_league_standings, get_recent_matches

load_dotenv()

# Initialize Gemini Client
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

# Define tools array
tools_list = [get_league_standings, get_recent_matches]

SYSTEM_INSTRUCTION = """
You are an expert tactical football analyst and match outcome prediction agent.
Your goal is to evaluate upcoming matches using live league standings, team form, and tactical reasoning.

Follow this process:
1. Fetch current standings and recent performance using available tools if required.
2. Analyze attacking/defensive capability, home advantage, and momentum.
3. Provide a structured response:
   - Match Context & Form Analysis
   - Key Tactical Factors
   - Outcome Probabilities (Home Win %, Draw %, Away Win %)
   - Predicted Final Scoreline
"""

def run_agent(user_prompt: str) -> str:
    """
    Run the match prediction agent and return the prediction text.
    
    Args:
        user_prompt: The match prediction prompt
        
    Returns:
        The agent's prediction as a string
    """
    # Use Chat API with automatic function calling (recommended by Google)
    chat = client.chats.create(
        model="gemini-3.6-flash",
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_INSTRUCTION,
            tools=tools_list,
            temperature=0.3,
        ),
    )

    response = chat.send_message(user_prompt)
    return response.text

if __name__ == "__main__":
    prompt = "Predict the outcome of an upcoming Premier League match between Arsenal and Chelsea. Check current standings first."
    prediction = run_agent(prompt)
    print("\n--- AGENT PREDICTION RESPONSE ---\n")
    print(prediction)