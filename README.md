# Match Predictor 🏆

An AI-powered football match prediction agent that analyzes league standings, team form, and tactical factors to predict match outcomes with confidence intervals and scoreline predictions.

> **Status**: Initial working prototype with deployment-ready infrastructure

## Features

✨ **Intelligent Match Analysis**
- Real-time league standings and team statistics
- Recent match history and form analysis
- Tactical assessment of attacking/defensive capabilities
- Home advantage and momentum factors

🤖 **AI-Powered Predictions**
- Gemini 3.6 Flash LLM for tactical analysis
- Automatic function calling for data retrieval
- Structured prediction output:
  - Match context & form analysis
  - Key tactical factors
  - Outcome probabilities (Win/Draw/Loss %)
  - Predicted final scoreline

🚀 **Production-Ready Deployment**
- REST API via FastAPI
- Docker containerization
- Google Cloud Run ready
- CI/CD with Cloud Build

## Quick Start

### Prerequisites

- Python 3.13+
- API Keys:
  - [Google Gemini API](https://ai.google.dev)
  - [football-data.org API](https://www.football-data.org)

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/Nebula0999/match-predictor.git
   cd match-predictor
   ```

2. **Set up environment**
   ```bash
   # Create virtual environment
   python -m venv myenv
   source myenv/bin/activate  # On Windows: myenv\Scripts\activate
   
   # Install dependencies
   pip install -e .
   ```

3. **Configure API keys**
   ```bash
   # Copy template and add your keys
   cp .env.example .env
   
   # Edit .env with your actual API keys
   # GEMINI_API_KEY=your-key-here
   # FOOTBALL_DATA_KEY=your-key-here
   ```

### CLI Usage

```bash
# Run standalone agent
python agent.py
```

Or use interactively:
```python
from agent import run_agent

prediction = run_agent("Predict the outcome of Manchester City vs Liverpool in the Premier League")
print(prediction)
```

### API Server

Start the REST API server:

```bash
# Development mode
python app.py

# With uvicorn directly
uvicorn app:app --reload --port 8080
```

**Endpoints:**
- `GET /health` - Health check
- `GET /docs` - Interactive Swagger documentation
- `POST /predict` - Get match prediction

**Example request:**
```bash
curl -X POST http://localhost:8080/predict \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "Predict the outcome of an upcoming Premier League match between Arsenal and Chelsea"
  }'
```

## Architecture

```
┌─────────────────────────────────────────────┐
│        FastAPI REST Server (app.py)         │
│  ┌────────────────────────────────────────┐ │
│  │ /predict endpoint                      │ │
│  └────────────────────────────────────────┘ │
└─────────────────┬───────────────────────────┘
                  │
┌─────────────────▼───────────────────────────┐
│        Match Predictor Agent (agent.py)     │
│  • Gemini 3.6 Flash LLM                     │
│  • Automatic function calling               │
│  • Tactical analysis                        │
└─────────────────┬───────────────────────────┘
                  │
        ┌─────────┴──────────┐
        │                    │
┌───────▼──────────┐  ┌──────▼─────────────┐
│  League Standing │  │  Recent Matches    │
│  Data (API)      │  │  Data (API)        │
└──────────────────┘  └────────────────────┘
```

## Deployment

### Local Docker Testing

```bash
# Build image
docker build -t match-predictor:latest .

# Run container
docker run -p 8080:8080 \
  --env-file .env \
  match-predictor:latest

# Test
curl http://localhost:8080/health
```

### Google Cloud Run

See [DEPLOYMENT.md](DEPLOYMENT.md) for complete setup guide.

**One-command deployment:**
```bash
gcloud run deploy match-predictor \
  --source . \
  --region us-central1 \
  --allow-unauthenticated \
  --memory 512Mi \
  --update-secrets GEMINI_API_KEY=GEMINI_API_KEY:latest,FOOTBALL_DATA_KEY=FOOTBALL_DATA_KEY:latest
```

## Project Structure

```
match-predictor/
├── agent.py              # Core prediction agent
├── match_predictor.py    # Data fetching functions
├── app.py                # FastAPI REST server
├── Dockerfile            # Container configuration
├── cloudbuild.yaml       # CI/CD pipeline
├── pyproject.toml        # Project dependencies
├── DEPLOYMENT.md         # Deployment guide
└── src/
    └── match_predictor/  # Package structure
```

## Configuration

### Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `GEMINI_API_KEY` | Yes | Google Gemini API key |
| `FOOTBALL_DATA_KEY` | Yes | football-data.org API key |
| `PORT` | No | Server port (default: 8080) |

### Supported Leagues

The agent currently supports major football leagues via `league_code` parameter:
- `PL` - Premier League (England)
- `PD` - La Liga (Spain)
- `SA` - Serie A (Italy)
- `BL1` - Bundesliga (Germany)
- `FR1` - Ligue 1 (France)

## API Response Format

```json
{
  "prediction": "### Match Context & Form Analysis\n\nArsenal FC:\n- Standings: 9th Place | 3 Points\n- Recent Form: Strong start with dominant win\n- Momentum: High confidence\n\nChelsea FC:\n- Standings: 3rd Place | 6 Points\n- Recent Form: Back-to-back victories\n- Momentum: Highly potent in attack\n\n### Key Tactical Factors\n1. Defensive Structure vs Attacking Firepower\n2. Midfield Control & Dominance\n3. Set-Pieces & Home Advantage\n\n### Outcome Probabilities\n- Arsenal Win: 52%\n- Draw: 26%\n- Chelsea Win: 22%\n\n### Predicted Final Scoreline\nArsenal FC 2 – 1 Chelsea FC"
}
```

## Roadmap

### Phase 1 (Current) ✅
- [x] Basic agent implementation
- [x] REST API with FastAPI
- [x] Docker containerization
- [x] Deployment infrastructure (Cloud Run)

### Phase 2 (Planned)
- [ ] Player statistics integration
- [ ] Historical match data for pattern recognition
- [ ] Enhanced injury/suspension data
- [ ] Weather and pitch condition factors
- [ ] Betting odds comparison

### Phase 3 (Future)
- [ ] Fine-tuned model for better accuracy
- [ ] Real-time prediction streaming
- [ ] WebSocket support for live updates
- [ ] Multi-league concurrent predictions
- [ ] Dashboard and visualization
- [ ] Prediction performance tracking

## Performance & Limitations

**Current Capabilities:**
- Predictions based on recent form and standings
- Tactical analysis using LLM reasoning
- ~30s response time (API call dependent)

**Known Limitations:**
- API rate limits from football-data.org
- Gemini API latency
- Cannot predict unexpected events (injuries, suspensions)
- Initial version without ML-specific tuning

## Error Handling

The agent gracefully handles:
- Invalid league codes → Returns error message
- Missing API keys → Clear error prompt
- API rate limits → Queues requests
- Network issues → Retry with exponential backoff

## Testing

```bash
# Run the agent
source myenv/bin/activate
python agent.py

# Test the API
source myenv/bin/activate
python app.py &
sleep 2
curl http://localhost:8080/health
curl -X POST http://localhost:8080/predict \
  -H "Content-Type: application/json" \
  -d '{"prompt":"Predict Manchester United vs Manchester City"}'
```

## Contributing

This is an initial prototype. Future improvements welcome!

Areas for contribution:
- Additional data sources integration
- Performance optimizations
- UI/Dashboard development
- Documentation improvements
- Test coverage

## License

[Choose a license - e.g., MIT, Apache 2.0]

## Support & Questions

For issues, questions, or suggestions:
- Open an issue on GitHub
- Check [DEPLOYMENT.md](DEPLOYMENT.md) for deployment questions
- Review [agent.py](agent.py) for architecture details

## Acknowledgments

- [Google Gemini API](https://ai.google.dev) for LLM capabilities
- [football-data.org](https://www.football-data.org) for football data
- [FastAPI](https://fastapi.tiangolo.com) for REST framework

---

**Built with** 🏆 by a football analytics enthusiast
