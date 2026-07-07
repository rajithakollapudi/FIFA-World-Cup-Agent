import requests
from bs4 import BeautifulSoup
from ddgs import DDGS
from google import genai
from google.genai import errors as genai_errors
import os
import time
import re
from datetime import date, timedelta

client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))

# --- Tools ---
JS_HEAVY_SITES = ("sofascore.com", "fifa.com", "flashscore.com", "livescore.com", "whoscored.com")

def search_news(query: str) -> list:
    ddgs = DDGS()
    results = ddgs.news(query, max_results=8)
    return results or []

def search_web(query: str) -> list:
    ddgs = DDGS()
    results = ddgs.text(query, max_results=8)
    return results or []

def read_webpage(url: str) -> str:
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0 Safari/537.36"}
    response = requests.get(url, timeout=10, headers=headers)
    soup = BeautifulSoup(response.text, "html.parser")
    for tag in soup(["script", "style", "nav", "footer", "header"]):
        tag.decompose()
    text = " ".join(soup.get_text(separator=" ").split())
    return text[:8000]

# --- Agent ---
def run_agent(question: str) -> str:

    # Step 1 - Search news first (best for live/today results), then web
    today = date.today()
    tomorrow = today + timedelta(days=1)
    date_context = f"today {today.strftime('%B %d %Y')} tomorrow {tomorrow.strftime('%B %d %Y')}"
    print("Agent: Searching the web...")
    search_query = f"FIFA World Cup 2026 {question} {date_context}"

    news_results = search_news(search_query)
    web_results = search_web(search_query)

    # Build snippet context from both
    snippets = ""
    for r in news_results:
        snippets += f"[NEWS] {r.get('title','')}\nSource: {r.get('url', r.get('href',''))}\nSummary: {r.get('body','')}\n\n"
    for r in web_results:
        snippets += f"[WEB] {r.get('title','')}\nURL: {r.get('href','')}\nSummary: {r.get('body','')}\n\n"

    # Step 2 - Try reading a static (non-JS) page for deeper content
    page_content = ""
    for r in web_results:
        url = r.get('href', '')
        if any(site in url for site in JS_HEAVY_SITES):
            continue
        try:
            print(f"Agent: Reading {url}")
            content = read_webpage(url)
            if len(content) > 500:
                page_content = content
                break
        except Exception:
            continue

    # Step 3 - Answer using snippets + page content
    answer_prompt = f"""You are a FIFA World Cup 2026 assistant.
Today's date is {today.strftime('%B %d, %Y')}. Tomorrow is {tomorrow.strftime('%B %d, %Y')}.
Answer the question using ONLY the information below. Ignore any results that refer to past dates.
Be specific with scores, team names, match times, and venues if available.

News & Search Snippets:
{snippets}

Webpage Content:
{page_content}

Question: {question}

Give a clear, direct answer based only on current/upcoming matches."""

    for attempt in range(3):
        try:
            final_response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=answer_prompt
            )
            return final_response.text
        except genai_errors.ClientError as e:
            if "429" in str(e):
                wait = 60
                match = re.search(r'retry in (\d+)', str(e))
                if match:
                    wait = int(match.group(1)) + 5
                print(f"Rate limit hit. Waiting {wait}s before retrying... (attempt {attempt+1}/3)")
                time.sleep(wait)
            else:
                raise
    return "Error: Gemini API rate limit exceeded. You've used all 20 free daily requests. Try again tomorrow or upgrade your plan."

# --- Run ---
if __name__ == "__main__":
    while True:
        question = input("\nAsk about FIFA World Cup (or 'quit'): ").strip()
        if question.lower() == "quit":
            break
        print("\nAnswer:", run_agent(question))