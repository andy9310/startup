# planner/generate_plan.py
import json, os
from typing import List, Dict, Any
from planner.probe import run_probe  # 下面有樣板
from planner.llm import OpenAIClient   # 或 AzureOpenAIClient

llm = OpenAIClient(model="gpt-4o-mini")

# 你可以接 OpenAI 或本地 LLM；這裡留接口
class LLMClient:
    def __init__(self, provider="openai", model="gpt-4.1-mini"):
        self.provider = provider
        self.model = model
    def complete_json(self, prompt: str) -> Dict[str, Any]:
        # TODO: 接你的 LLM API，回傳 JSON dict
        # 例如 OpenAI:
        # from openai import OpenAI
        # client = OpenAI()
        # resp = client.chat.completions.create(model=self.model, messages=[{"role":"user","content":prompt}])
        # return json.loads(resp.choices[0].message.content)
        raise NotImplementedError("Plug your LLM here")

def build_prompt(brand_brief: str, sites: List[str], probe_summary: str, schema_snippet: str) -> str:
    return f"""You are a data extraction planner...
            BRAND_BRIEF:
            {brand_brief}

            SITES:
            {json.dumps(sites, indent=2)}

            PROBE_SUMMARY:
            {probe_summary}

            SCHEMA:
            {schema_snippet}

            Return ONLY JSON adhering to SCHEMA.
            """

def generate_plan(brand_brief: str, sites: List[str], llm: LLMClient, max_pages_probe=12) -> Dict[str, Any]:
    probe = run_probe(sites, max_pages_probe=max_pages_probe)
    probe_summary = json.dumps(probe, ensure_ascii=False, indent=2)[:12000]  # 控制長度
    schema_snippet = open("planner/plan_schema.json","r",encoding="utf-8").read()
    prompt = build_prompt(brand_brief, sites, probe_summary, schema_snippet)
    plan = llm.complete_json(prompt)
    return plan

plan = generate_plan(brand_brief, sites, llm, max_pages_probe=12)
with open("extraction_plan.json", "w", encoding="utf-8") as f:
    json.dump(plan, f, ensure_ascii=False, indent=2)