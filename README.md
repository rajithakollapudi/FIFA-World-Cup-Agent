# FIFA World Cup 2026 AI Agent

A conversational AI agent that answers questions about the FIFA World Cup 2026 — live results, upcoming schedules, team stats, and more.

## How It Works

1. **Search** — Queries DuckDuckGo news and web results for up-to-date FIFA World Cup information
2. **Read** — Scrapes the most relevant static webpage for deeper content
3. **Answer** — Uses Google Gemini 2.5 Flash to generate a clear, accurate response

## Features

- Live match results and scores
- Upcoming match schedules
- Date-aware queries ("today", "tomorrow" resolve to actual dates)
- Skips JavaScript-heavy sites that can't be scraped
- Auto-retries on API rate limits

## Setup

### 1. Clone the repository

```bash
git clone https://github.com/rajithakollapudi/FIFA-World-Cup-Agent.git
cd FIFA-World-Cup-Agent
```

### 2. Create and activate a virtual environment

```bash
python -m venv agentenv
agentenv\Scripts\activate   # Windows
```

### 3. Install dependencies

```bash
pip install requests beautifulsoup4 ddgs google-genai
```

### 4. Set your Gemini API key

Get a free API key from [Google AI Studio](https://aistudio.google.com/app/apikey), then set it in your terminal:

```cmd
set GEMINI_API_KEY=your_api_key_here
```

### 5. Run the agent

```bash
python FIFAagent.py
```

## Usage

```
Ask about FIFA World Cup (or 'quit'): Who won today's matches?
Ask about FIFA World Cup (or 'quit'): What is the schedule for tomorrow?
Ask about FIFA World Cup (or 'quit'): When is the final match?
Ask about FIFA World Cup (or 'quit'): quit
```

## Dependencies

| Package | Purpose |
|---|---|
| `requests` | Fetching webpage content |
| `beautifulsoup4` | Parsing HTML |
| `ddgs` | DuckDuckGo search (news + web) |
| `google-genai` | Gemini 2.5 Flash LLM |

## Notes

- The free Gemini API tier allows **20 requests/day**. Upgrade at [Google AI Studio](https://aistudio.google.com) for higher limits.
- JavaScript-heavy sports sites (FIFA.com, Sofascore, etc.) are skipped in favour of static pages that can be scraped reliably.
