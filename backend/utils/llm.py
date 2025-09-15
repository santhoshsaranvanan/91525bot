import os
import requests
from dotenv import load_dotenv

class GeminiLLM:
    def __init__(self, api_key="AIzaSyDFcr_Hn33dyKZ28UfvgiAiaSxM1jOHHCY"):
        self.api_key = api_key
        self.endpoint = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent"

    def run(self, prompt):
        headers = {"Content-Type": "application/json", "X-goog-api-key": self.api_key}
        data = {"contents": [{"parts": [{"text": prompt}]}]}
        try:
            response = requests.post(self.endpoint, headers=headers, json=data)
            response.raise_for_status()
            result = response.json()
            return result['candidates'][0]['content']['parts'][0]['text']
        except:
            return "❌ Failed to get response from Gemini API"

async def call_gemini(prompt):
    load_dotenv()
    api_key ="AIzaSyDFcr_Hn33dyKZ28UfvgiAiaSxM1jOHHCY"
    llm = GeminiLLM(api_key)
    return llm.run(prompt)
