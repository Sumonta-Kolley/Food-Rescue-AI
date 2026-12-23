"""First 10-minute Gemini exercise."""
import os
from dotenv import load_dotenv
from google import genai

load_dotenv()
key = os.getenv('GEMINI_API_KEY')
if not key or key == 'YOUR_API_KEY_HERE':
    raise SystemExit('Please set GEMINI_API_KEY in .env first.')

client = genai.Client(api_key=key)
try:
    reply = client.interactions.create(
        model=os.getenv('GEMINI_MODEL', 'gemini-3.8-flash'),
        input='Suggest two simple ways a college hostel can reduce food waste.'
    )
    print(reply.output_text)
finally:
    client.close()
