import feedparser
import requests
import os
import markdown

from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

# -----------------------------
# API KEYS
# -----------------------------
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
RESEND_API_KEY = os.getenv("RESEND_API_KEY")

client = OpenAI(api_key=OPENAI_API_KEY)

# -----------------------------
# DYNAMIC SUBSCRIBER LIST (FROM SUPABASE)
# -----------------------------
# This replaces your old hardcoded list and pulls fresh emails directly from your database
endpoint = f"{os.getenv('SUPABASE_URL')}/rest/v1/subscribers?select=email"
headers_supabase = {
    "apikey": os.getenv("SUPABASE_KEY"),
    "Authorization": f"Bearer {os.getenv('SUPABASE_KEY')}"
}

try:
    response = requests.get(endpoint, headers=headers_supabase)
    response.raise_for_status()
    # Read the data rows cleanly out of the JSON response block
    subscribers = [row['email'] for row in response.json()]
except Exception as e:
    print(f"Error reading subscribers database: {e}")
    # Fallback to keep your core emails safe if the database connection ever drops
    subscribers = ["famartinez@gmail.com", "famartinez28@outlook.com"]

print(f"Found {len(subscribers)} live active newsletter readers.")

# -----------------------------
# RSS FEEDS
# -----------------------------
rss_feeds = [
    "https://www.boxingscene.com/rss/news.xml",
    "https://www.espn.com/espn/rss/boxing/news"
]

# -----------------------------
# COLLECT HEADLINES
# -----------------------------
headlines = []

for feed_url in rss_feeds:
    feed = feedparser.parse(feed_url)

    for entry in feed.entries[:5]:
        headlines.append(f"- {entry.title}")

news_text = "\n".join(headlines)

print("Collected Headlines:")
print(news_text)

# -----------------------------
# GPT SUMMARY
# -----------------------------
prompt = f"""
You are a boxing news analyst.

Create a short morning boxing newsletter. Also mention the upcoming fights this weekend.

Make it exciting and easy to read.

Today's headlines:
{news_text}
"""

response = client.chat.completions.create(
    model="gpt-4.1-mini",
    messages=[
        {"role": "user", "content": prompt}
    ]
)

newsletter = response.choices[0].message.content

print("\nNEWSLETTER:\n")
print(newsletter)

# -----------------------------
# CONVERT MARKDOWN TO CLEAN HTML
# -----------------------------
html_content = markdown.markdown(newsletter)

# Professional email layout container with clean typography and spacing
styled_email_html = f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
            line-height: 1.6;
            color: #222222;
            background-color: #f4f4f5;
            margin: 0;
            padding: 20px;
        }}
        .container {{
            max-width: 600px;
            margin: 0 auto;
            background: #ffffff;
            padding: 30px;
            border-radius: 8px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.05);
            border: 1px solid #e4e4e7;
        }}
        h1, h2, h3 {{
            color: #111111;
            margin-top: 24px;
            font-weight: 700;
        }}
        hr {{
            border: 0;
            border-top: 1px solid #e4e4e7;
            margin: 24px 0;
        }}
        p {{
            margin-bottom: 16px;
        }}
    </style>
</head>
<body>
    <div class="container">
        {html_content}
    </div>
</body>
</html>
"""

# -----------------------------
# SEND EMAIL WITH RESEND (LOOP)
# -----------------------------
url = "https://api.resend.com/emails"

headers_resend = {
    "Authorization": f"Bearer {RESEND_API_KEY}",
    "Content-Type": "application/json"
}

print("\n--- STARTING EMAIL BLAST ---")

# This loops through your dynamic subscriber list from Supabase
for recipient in subscribers:
    payload = {
        "from": "newsletter@frank-martinez.com",  # Your clean apex domain email
        "to": [recipient],
        "subject": "🥊 Daily Boxing Brief",
        "html": styled_email_html
    }

    res = requests.post(url, json=payload, headers=headers_resend)
    
    print(f"Sent to: {recipient} | Status: {res.status_code}")
    if res.status_code != 200:
        print(f"Error Details: {res.text}")

print("--- EMAIL BLAST COMPLETE ---")