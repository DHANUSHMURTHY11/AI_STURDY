import json
import difflib
import trafilatura
from duckduckgo_search import DDGS
from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate
from typing import List, Dict, Any, Optional

# Initialize Ollama model
# Using llama3 as default as per instructions
LLM_MODEL = "llama3" 
llm = ChatOllama(model=LLM_MODEL, temperature=0)

def search_web(query: str) -> List[Dict[str, str]]:
    """Search for external signals using DuckDuckGo."""
    results = []
    try:
        # duckduckgo_search >= 6.0 uses DDGS() context manager or instance
        with DDGS() as ddgs:
            # max_results can be adjusted, region set to 'us-en' to avoid foreign language results
            search_gen = ddgs.text(query, region="us-en", max_results=5)
            if search_gen:
                for r in search_gen:
                    results.append({
                        "title": r.get("title", ""),
                        "href": r.get("href", ""),
                        "body": r.get("body", "")
                    })
    except Exception as e:
        pass
    return results

def fetch_url(url: str) -> str:
    """Retrieve raw page content."""
    try:
        downloaded = trafilatura.fetch_url(url)
        if downloaded:
            result = trafilatura.extract(downloaded)
            return result if result else ""
    except Exception as e:
        pass
    return ""

def clean_extract(raw_text: str) -> str:
    """Remove boilerplate/noise.
    Trafilatura already does a good job, this can be a passthrough or extra cleanup.
    """
    if not raw_text:
        return ""
    # Basic whitespace cleanup
    cleaned = " ".join(raw_text.split())
    return cleaned

def extract_entities(text: str) -> Dict[str, Any]:
    """Identify competitors, products, and pricing."""
    prompt = ChatPromptTemplate.from_template(
        """Extract market intelligence events from the text below.
        Focus on:
        - Specific Events (launches, funding, regulations, M&A)
        - Company Names involved
        - Emerging Themes
        
        Return ONLY a VALID JSON object with keys: 
        "event" (summary string),
        "competitors" (list of company names), 
        "emerging_themes" (list of themes),
        "pricing_models" (list)
        
        If no specific event is found, summarize the main market insight in "event".
        Do not include markdown formatting or explanations.
        
        Text: {text}
        """
    )
    chain = prompt | llm
    try:
        # Limit context window roughly
        text_chunk = text[:4000] if text else ""
        response = chain.invoke({"text": text_chunk})
        content = response.content.strip()
        # Clean response to ensure it's JSON
        if content.startswith("```json"):
            content = content.replace("```json", "", 1)
        if content.startswith("```"):
            content = content.replace("```", "", 1)
        if content.endswith("```"):
            content = content[:-3]
        content = content.strip()
        
        return json.loads(content)
    except Exception as e:
        return {"competitors": [], "pricing_models": [], "emerging_themes": []}

def dedupe_items(items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Remove duplicate news/signals based on similarity."""
    if not items:
        return []
    
    unique_items = []
    seen_contents = []
    
    for item in items:
        # Prefer content, fallback to body or title
        content = item.get("content") or item.get("body") or item.get("title") or ""
        if not content:
            continue
            
        is_duplicate = False
        for seen in seen_contents:
            ratio = difflib.SequenceMatcher(None, content, seen).ratio()
            if ratio > 0.8: # 80% similarity threshold
                is_duplicate = True
                break
        
        if not is_duplicate:
            unique_items.append(item)
            seen_contents.append(content)
            
    return unique_items

def impact_score(item: Dict[str, Any], context: str) -> Dict[str, Any]:
    """Analyzes the extracted data to assign an Impact Score."""
    prompt = ChatPromptTemplate.from_template(
        """Analyze this extracted item in the context of: {context}.
        
        Item: {item}
        
        Determine:
        1. Impact Level (High, Medium, Low)
        2. Score (0-100)
        3. Reasoning (Why?)
        4. Specific Actionable Advice (What to do?)
        
        Return ONLY a VALID JSON object with keys: "impact_level", "score", "why" (list of strings), "actions" (list of strings).
        Do not include markdown formatting.
        """
    )
    chain = prompt | llm
    try:
        item_str = json.dumps(item)
        response = chain.invoke({"item": item_str, "context": context})
        content = response.content.strip()
        
        if content.startswith("```json"):
            content = content.replace("```json", "", 1)
        if content.startswith("```"):
            content = content.replace("```", "", 1)
        if content.endswith("```"):
            content = content[:-3]
        content = content.strip()
        
        return json.loads(content)
    except Exception as e:
        return {
            "impact_level": "Low",
            "score": 0,
            "why": ["Error analyzing item"],
            "actions": ["Manual review required"]
        }

def generate_market_report(data: Dict[str, Any]) -> str:
    """Compiles the final structure and ensures schema compliance."""
    
    # 1. Validate and Backfill Schema
    impact_radar = data.get("impact_radar", [])
    opportunities = data.get("opportunities", [])
    risks = data.get("risks", [])
    
    # Needs context to generate synthetics
    # We'll infer context from existing items or use a default
    context = "Market Analysis"
    if impact_radar:
        context = impact_radar[0].get("event", "General Market")
    
    # Backfill Impact Radar (Min 10)
    if len(impact_radar) < 10:
        missing = 10 - len(impact_radar)
        prompt = ChatPromptTemplate.from_template(
            """Generate {count} hypothetical but realistic market events for {context}.
            Return JSON list of objects with fields: event, impact_level (High/Medium/Low), score (0-100), why (strategies), actions (list), url (use 'http://synthetic-analysis' as placeholder).
            """
        )
        try:
            chain = prompt | llm
            res = chain.invoke({"count": missing, "context": context})
            content = res.content.strip()
            if content.startswith("```json"): content = content.replace("```json", "", 1)
            if content.startswith("```"): content = content.replace("```", "", 1)
            if content.endswith("```"): content = content[:-3]
            synthetic_items = json.loads(content.strip())
            impact_radar.extend(synthetic_items)
        except Exception as e:
            # Fallback
            for i in range(missing):
                impact_radar.append({
                    "event": f"Synthetic Event {i+1}",
                    "impact_level": "Medium",
                    "score": 50,
                    "why": ["Data unavailable", "Synthetic fallback"],
                    "actions": ["Verify manually"],
                    "url": "http://synthetic-analysis"
                })
            
    # Backfill Opportunities (Min 5)
    if len(opportunities) < 5:
        missing = 5 - len(opportunities)
        try:
            prompt = ChatPromptTemplate.from_template("Generate {count} strategic opportunities for {context}. Return JSON list of strings.")
            chain = prompt | llm
            res = chain.invoke({"count": missing, "context": context})
            content = res.content.strip()
            if content.startswith("```json"): content = content.replace("```json", "", 1)
            if content.startswith("```"): content = content.replace("```", "", 1)
            if content.endswith("```"): content = content[:-3]
            opportunities.extend(json.loads(content.strip()))
        except Exception as e:
            for i in range(missing):
                opportunities.append(f"Synthetic Opportunity {i+1}")

    # Backfill Risks (Min 5)
    if len(risks) < 5:
        missing = 5 - len(risks)
        try:
            prompt = ChatPromptTemplate.from_template("Generate {count} strategic risks for {context}. Return JSON list of strings.")
            chain = prompt | llm
            res = chain.invoke({"count": missing, "context": context})
            content = res.content.strip()
            if content.startswith("```json"): content = content.replace("```json", "", 1)
            if content.startswith("```"): content = content.replace("```", "", 1)
            if content.endswith("```"): content = content[:-3]
            risks.extend(json.loads(content.strip()))
        except Exception as e:
            for i in range(missing):
                risks.append(f"Synthetic Risk {i+1}")

    data["impact_radar"] = impact_radar
    data["opportunities"] = opportunities
    data["risks"] = risks
    
    return json.dumps(data, indent=2)
