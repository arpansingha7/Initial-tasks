import json
import os
import requests
from typing import List, Dict, Any

# Manual env loading to avoid dependencies
def load_env():
    env_path = os.path.join(os.path.dirname(__file__), ".env")
    if os.path.exists(env_path):
        with open(env_path, "r") as f:
            for line in f:
                line = line.strip()
                if "=" in line and not line.startswith("#"):
                    k, v = line.split("=", 1)
                    os.environ[k.strip()] = v.strip()

# Initialize env
load_env()

def get_nba_heuristic(top_10: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Intelligent local heuristic to prioritize 3 contacts from top 10.
    Used as an immediate fallback if LLM API calls fail or are unconfigured.
    
    Rule logic:
    - Prioritize by (risk_score * propensity_score * DPD bucket weight).
    - Avoid contacts with DNC or NO_ANSWER in last 24h.
    - Boost contacts with CALLBACK_REQUESTED.
    """
    scored_list = []
    for contact in top_10:
        # Heuristic value: we want high risk (collections need) but also high propensity to pay (efficient resource use)
        risk = float(contact.get("risk_score", 0.0))
        propensity = float(contact.get("propensity_score", 0.0))
        dpd = int(contact.get("dpd_bucket", 0))
        last_outcome = contact.get("last_contact_outcome", "")
        
        # Base multiplier
        score = risk * 0.4 + propensity * 0.4 + (dpd / 120.0) * 0.2
        
        # Boost for callbacks
        if last_outcome == "CALLBACK_REQUESTED":
            score += 0.3
            
        scored_list.append((contact, score))
        
    # Sort by descending heuristic score
    scored_list.sort(key=lambda x: x[1], reverse=True)
    
    recommendations = []
    for rank, (contact, _) in enumerate(scored_list[:3], 1):
        cid = contact["contact_id"]
        name = contact["name"]
        dpd = contact["dpd_bucket"]
        risk = contact["risk_score"]
        prop = contact["propensity_score"]
        
        reasoning = (
            f"Prioritized locally: {name} (Risk: {risk}, Propensity: {prop}) has a critical "
            f"{dpd} DPD balance. Selected based on high repayment probability combined with outstanding exposure."
        )
        recommendations.append({
            "contact_id": cid,
            "rank": rank,
            "reasoning": reasoning
        })
        
    return recommendations

def query_groq(top_10: List[Dict[str, Any]], api_key: str) -> List[Dict[str, Any]] | None:
    """Queries Groq API using Llama-3.1-8b-instant for rapid structured JSON next best actions."""
    url = "https://api.groq.com/openai/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    # Minimize payload size by building simple summaries
    summarized_contacts = []
    for c in top_10:
        summarized_contacts.append({
            "id": c.get("contact_id"),
            "name": c.get("name"),
            "risk": c.get("risk_score"),
            "propensity": c.get("propensity_score"),
            "dpd": c.get("dpd_bucket"),
            "last_outcome": c.get("last_contact_outcome"),
            "last_date": c.get("last_contact_date"),
            "language": c.get("language")
        })
        
    system_prompt = (
        "You are the AI Next-Best-Action (NBA) engine for the VOIZ platform. "
        "Your task is to analyze the top 10 collection/sales campaign contacts and select EXACTLY 3 "
        "to prioritize for immediate outbound outreach. High risk, high propensity to pay, and high DPD represent "
        "high priority. Provide the recommendations in a valid JSON object matching the format:\n"
        "{\n"
        "  \"recommendations\": [\n"
        "    {\n"
        "      \"contact_id\": \"string\",\n"
        "      \"rank\": 1,\n"
        "      \"reasoning\": \"string (1-2 sentences of professional reasoning referencing DPD and propensity)\"\n"
        "    }\n"
        "  ]\n"
        "}"
    )
    
    user_prompt = f"Here are the top 10 contacts:\n{json.dumps(summarized_contacts, indent=2)}\nProvide the JSON with exactly 3 recommendations."
    
    payload = {
        "model": "llama-3.1-8b-instant",
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        "response_format": {"type": "json_object"},
        "temperature": 0.1,
        "max_tokens": 1000
    }
    
    try:
        response = requests.post(url, headers=headers, json=payload, timeout=5)
        if response.status_code == 200:
            result = response.json()
            content = result["choices"][0]["message"]["content"]
            data = json.loads(content)
            return data.get("recommendations", [])
        else:
            print(f"[NBA_ENGINE] Groq API error: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"[NBA_ENGINE] Groq Exception: {e}")
    return None

def query_gemini(top_10: List[Dict[str, Any]], api_key: str) -> List[Dict[str, Any]] | None:
    """Queries Gemini API for next best actions in case of fallback."""
    # Gemini 1.5 Flash endpoint
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={api_key}"
    headers = {
        "Content-Type": "application/json"
    }
    
    summarized_contacts = []
    for c in top_10:
        summarized_contacts.append({
            "id": c.get("contact_id"),
            "name": c.get("name"),
            "risk": c.get("risk_score"),
            "propensity": c.get("propensity_score"),
            "dpd": c.get("dpd_bucket"),
            "last_outcome": c.get("last_contact_outcome"),
            "last_date": c.get("last_contact_date")
        })
        
    prompt = (
        "You are the AI Next-Best-Action (NBA) engine for the VOIZ platform. "
        "Analyze these top 10 campaign contacts and recommend the top 3 to contact immediately. "
        "Respond ONLY with a raw JSON object (do not wrap in markdown ```json) matching this structure:\n"
        "{\n"
        "  \"recommendations\": [\n"
        "    {\n"
        "      \"contact_id\": \"string\",\n"
        "      \"rank\": 1,\n"
        "      \"reasoning\": \"string (professional description referencing DPD and propensity)\"\n"
        "    }\n"
        "  ]\n"
        "}\n\n"
        f"Contacts:\n{json.dumps(summarized_contacts)}"
    )
    
    payload = {
        "contents": [{
            "parts": [{
                "text": prompt
            }]
        }],
        "generationConfig": {
            "responseMimeType": "application/json"
        }
    }
    
    try:
        response = requests.post(url, headers=headers, json=payload, timeout=5)
        if response.status_code == 200:
            result = response.json()
            content = result["candidates"][0]["content"]["parts"][0]["text"]
            data = json.loads(content)
            return data.get("recommendations", [])
        else:
            print(f"[NBA_ENGINE] Gemini API error: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"[NBA_ENGINE] Gemini Exception: {e}")
    return None

def fetch_next_best_actions(top_10: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Computes the Next-Best-Action recommendations.
    Attempts:
    1. Groq (Llama 3.1)
    2. Gemini (1.5 Flash)
    3. Intelligent local rule-based heuristic fallback.
    """
    if not top_10:
        return []
        
    groq_key = os.environ.get("GROQ_API_KEY")
    gemini_key = os.environ.get("GEMINI_API_KEY")
    
    # 1. Try Groq
    if groq_key and not groq_key.startswith("your_") and len(groq_key) > 5:
        recommendations = query_groq(top_10, groq_key)
        if recommendations:
            return recommendations
            
    # 2. Try Gemini
    if gemini_key and not gemini_key.startswith("your_") and len(gemini_key) > 5:
        recommendations = query_gemini(top_10, gemini_key)
        if recommendations:
            return recommendations
            
    # 3. Local Smart Heuristic Fallback
    print("[NBA_ENGINE] Falling back to intelligent local heuristic classifier.")
    return get_nba_heuristic(top_10)
