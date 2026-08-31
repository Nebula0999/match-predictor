import os
import httpx
from dotenv import load_dotenv

load_dotenv()

BASE_URL = "https://api.football-data.org/v4"
HEADERS = {"X-Auth-Token": os.getenv("FOOTBALL_DATA_KEY")}

def get_league_standings(league_code: str = "PL") -> str:
    """Fetch current league table standings."""
    url = f"{BASE_URL}/competitions/{league_code}/standings"
    with httpx.Client() as client:
        res = client.get(url, headers=HEADERS)
        if res.status_code != 200:
            return f"Error fetching standings: {res.text}"
        
        data = res.json()
        table = data["standings"][0]["table"]
        summary = [f"Rank {row['position']}: {row['team']['name']} | P: {row['playedGames']} W: {row['won']} D: {row['draw']} L: {row['lost']} Points: {row['points']}" for row in table[:10]]
        return "\n".join(summary)

def get_recent_matches(team_id: int) -> str:
    """Fetch the last 5 matches for a given team ID."""
    url = f"{BASE_URL}/teams/{team_id}/matches?status=FINISHED&limit=5"
    with httpx.Client() as client:
        res = client.get(url, headers=HEADERS)
        if res.status_code != 200:
            return f"Error fetching matches: {res.text}"
            
        matches = res.json().get("matches", [])
        history = []
        for m in matches:
            home = m["homeTeam"]["name"]
            away = m["awayTeam"]["name"]
            score = f"{m['score']['fullTime']['home']}-{m['score']['fullTime']['away']}"
            history.append(f"{home} vs {away}: {score}")
        return "\n".join(history)