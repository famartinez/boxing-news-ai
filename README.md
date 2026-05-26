# 🥊 Boxing News AI Newsletter

An automated daily boxing newsletter script that scrapes RSS feeds, summarizes them using OpenAI, and sends styled HTML emails via Resend.

## 🛠️ Features
- **Smart Scraper:** Gathers fresh data from Boxingscene and ESPN.
- **AI Summary:** Uses GPT-4.1-mini to rewrite headlines into an exciting morning read.
- **Clean Design:** Formatted with a modern, responsive HTML/CSS email layout.

## 🚀 Quick Start
1. Add your API keys to your local .env file.
2. Install dependencies: pip install feedparser requests python-dotenv openai markdown
3. Run it: python main.py