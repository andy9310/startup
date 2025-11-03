# planner/llm_openai.py
import os, json
from openai import OpenAI

class OpenAIClient:
    def __init__(self, model="gpt-4o-mini"):
        self.model = model
        self.client = OpenAI(api_key=os.environ["OPENAI_API_KEY"])

    def complete_json(self, prompt: str) -> dict:
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": "You are a data extraction planner that must return valid JSON only."},
                {"role": "user", "content": prompt},
            ],
            temperature=0.2,
            response_format={"type": "json_object"}  # ✅ 讓模型強制回傳 JSON
        )
        return json.loads(response.choices[0].message.content)
