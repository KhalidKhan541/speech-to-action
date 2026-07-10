# Speech-to-Action Routing Agent

An intelligent speech-to-action routing agent that analyzes transcribed user speech, classifies intent, extracts structured parameters, and routes requests to the correct action executor.

[![Python 3.10+](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://python.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Tests](https://img.shields.io/badge/Tests-Pytest-red.svg)](#testing)

---

## Features

- **Intent Classification** — Categorizes speech into 13 intent types with confidence scoring
- **Parameter Extraction** — Extracts structured data (dates, times, names, etc.) from natural speech
- **Clarification Engine** — Automatically detects missing information and generates follow-up questions
- **Dual Classification** — Rule-based (fast) or LLM-based (accurate) classification modes
- **Extensible Architecture** — Easy to add new intents and executors
- **REST API** — Ready-to-use FastAPI integration

---

## Architecture

```
┌─────────────────┐
│  Whisper STT    │
│  (Transcription)│
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Speech Router  │
│  ┌───────────┐  │
│  │Classifier │  │
│  └─────┬─────┘  │
│        ▼        │
│  ┌───────────┐  │
│  │ Extractor │  │
│  └─────┬─────┘  │
│        ▼        │
│  ┌───────────┐  │
│  │ Clarifier │  │
│  └─────┬─────┘  │
└────────┼────────┘
         │
         ▼
┌─────────────────┐
│  Action Plan    │
│  (JSON Output)  │
└─────────────────┘
```

---

## Supported Intents

| Intent | Description | Example |
|--------|-------------|---------|
| `calendar.create` | Schedule meetings/events | "schedule a meeting with Ali tomorrow at 3pm" |
| `calendar.query` | Check calendar | "what's on my calendar today" |
| `email.compose` | Draft/send emails | "send an email to John about the project" |
| `email.query` | Check inbox | "any emails from Sarah this week" |
| `web.search` | Search the web | "search for recent papers on diffusion models" |
| `code.run` | Execute code | "run the Python script" |
| `file.manage` | File operations | "open the document called report" |
| `system.control` | System commands | "turn up the volume" |
| `note.create` | Take notes | "take a note remember to buy groceries" |
| `task.create` | Create tasks | "add a task to review the PR by Friday" |
| `task.query` | View tasks | "what are my pending tasks" |
| `chitchat` | Greetings/small talk | "hello how are you" |
| `unclear` | Ambiguous input | "asdfghjkl" |

---

## Quick Start

### Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/speech-to-action.git
cd speech-to-action

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Basic Usage

```python
from speech_to_action import SpeechRouter

# Initialize router
router = SpeechRouter()

# Route a transcript
result = router.route("schedule a team sync with Ali tomorrow at 3pm")

# Access results
print(f"Intent: {result.intent}")
print(f"Confidence: {result.confidence}")
print(f"Parameters: {result.parameters}")
print(f"Needs Clarification: {result.clarification_needed}")

# Get JSON output
print(result.model_dump_json(indent=2))
```

### JSON Output

```json
{
  "intent": "calendar.create",
  "confidence": 0.97,
  "parameters": {
    "title": "team sync",
    "date": "tomorrow",
    "time": "15:00",
    "duration_minutes": null,
    "attendees": ["Ali"],
    "location": null,
    "recurrence": "none"
  },
  "raw_transcript": "schedule a team sync with Ali tomorrow at 3pm",
  "clarification_needed": false,
  "clarification_question": null
}
```

---

## API Server

### Running the API

```bash
# Install additional dependencies
pip install fastapi uvicorn

# Start the server
python -m examples.api_usage
# Or directly:
uvicorn examples.api_usage:app --reload --host 0.0.0.0 --port 8000
```

### API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/` | Health check |
| `POST` | `/route` | Route a single transcript |
| `POST` | `/route/batch` | Route multiple transcripts |
| `GET` | `/intents` | List all supported intents |

### Example API Request

```bash
curl -X POST http://localhost:8000/route \
  -H "Content-Type: application/json" \
  -d '{"transcript": "search for Python tutorials"}'
```

---

## Configuration

### Rule-Based vs LLM Classification

```python
# Rule-based (default, fast, no API key needed)
router = SpeechRouter(use_llm=False)

# LLM-based (more accurate, requires OpenAI API key)
router = SpeechRouter(use_llm=True, api_key="your-api-key")
```

### Adding Custom Intents

1. Add the intent to `IntentCategory` in `intents.py`
2. Add trigger keywords to `INTENT_TRIGGERS`
3. Add parameter schema to `INTENT_SCHEMAS`
4. Create an extractor method in `extractors.py`
5. Optionally create an executor in `executors/`

---

## Project Structure

```
speech-to-action/
├── speech_to_action/
│   ├── __init__.py          # Package initialization
│   ├── router.py            # Main routing logic
│   ├── intents.py           # Intent definitions and schemas
│   ├── extractors.py        # Parameter extraction
│   ├── clarifier.py         # Clarification engine
│   └── executors/           # Action executors
│       ├── __init__.py
│       ├── base.py          # Base executor class
│       ├── calendar.py      # Calendar actions
│       ├── email.py         # Email actions
│       ├── web.py           # Web search actions
│       ├── code.py          # Code execution actions
│       ├── file.py          # File management actions
│       ├── system.py        # System control actions
│       ├── note.py          # Note creation actions
│       └── task.py          # Task management actions
├── examples/
│   ├── basic_usage.py       # Basic usage examples
│   └── api_usage.py         # FastAPI integration
├── tests/
│   ├── __init__.py
│   └── test_router.py       # Comprehensive tests
├── requirements.txt         # Python dependencies
├── setup.py                 # Package setup
├── LICENSE                  # MIT License
└── README.md                # This file
```

---

## Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=speech_to_action --cov-report=html

# Run specific test
pytest tests/test_router.py -v
```

---

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## Roadmap

- [ ] Add Whisper STT integration for end-to-end pipeline
- [ ] Implement LLM-based parameter extraction
- [ ] Add more intent categories (weather, navigation, media)
- [ ] Create React/Vue frontend component
- [ ] Add WebSocket support for real-time streaming
- [ ] Implement multi-language support

---

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## Acknowledgments

- Built with Python and Pydantic for robust data validation
- Inspired by modern voice assistant architectures
- Designed for extensibility and easy integration
