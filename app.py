import os
import requests
from flask import Flask, render_template, request
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

# Fetch database credentials from your local .env
URL = os.getenv("SUPABASE_URL")
KEY = os.getenv("SUPABASE_KEY")

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/signup', methods=['POST'])
def signup():
    email = request.form.get('email')
    
    if email:
        try:
            # Build the explicit target endpoint for your subscribers table
            endpoint = f"{URL}/rest/v1/subscribers"
            
            headers = {
                "apikey": KEY,
                "Authorization": f"Bearer {KEY}",
                "Content-Type": "application/json",
                "Prefer": "return=minimal"
            }
            payload = {"email": email}
            
            # Post directly over standard web protocols
            res = requests.post(endpoint, json=payload, headers=headers)
            
            # Forces an exception if Supabase returns an error code (400s or 500s)
            res.raise_for_status()
            
            if res.status_code in [200, 201]:
                msg = "🔥 You are on the list! Check your inbox tomorrow at 8 AM."
            else:
                msg = "❌ Registration failed or email already registered."
                
        except Exception as e:
            # --- DEBUGGING LINES ADDED HERE ---
            print("\n🚨 --- RAW SUPABASE ERROR LOG --- 🚨")
            print(f"Error details: {e}")
            if 'res' in locals():
                print(f"Supabase Status Code: {res.status_code}")
                print(f"Supabase Response Body: {res.text}")
            print("------------------------------------\n")
            
            msg = "❌ Registration connection failed."
            
    return render_template('index.html', message=msg)

if __name__ == '__main__':
    app.run(debug=True, port=5000)