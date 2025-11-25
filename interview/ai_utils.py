import requests, json, re
from config import (
    OLLAMA_BASE_URL, OLLAMA_MODEL,
    PARAPHRASE_PROMPT, HINT_PROMPT, CLARIFY_PROMPT, EVALUATION_PROMPT
)




def _ollama_complete(prompt):
    resp = requests.post(f"{OLLAMA_BASE_URL}/api/generate", json={
        "model": OLLAMA_MODEL,
        "prompt": prompt,
    })

    # If response is separated JSON objects (Ollama stream style), concatenate response fields
    lines = [line.strip() for line in resp.text.splitlines() if line.strip()]
    if len(lines) > 1:
        # Likely NDJSON-style; stitch all 'response' fields
        result = ""
        for line in lines:
            try:
                obj = json.loads(line)
                val = obj.get("response")
                if val:
                    result += val
            except Exception:
                continue
        # Optional: strip excessive whitespace/artifacts
        return result.strip()
    else:
        # Single chunk; fallback to .json() if possible:
        try:
            data = resp.json()
            return data["response"].strip()
        except Exception:
            # Fallback: parse first JSON object in raw text
            match = re.search(r'{"response":\s*(.*?)[:}]', resp.text)
            return match.group(1).strip() if match else resp.text.strip()



def paraphrase_question(description):
    return _ollama_complete(PARAPHRASE_PROMPT.format(description=description))

def generate_hint_llm(description, latest_attempt, hint_history):
    return _ollama_complete(HINT_PROMPT.format(
        description=description,
        latest_attempt=latest_attempt or "",
        hint_history=hint_history or ""
    ))

def generate_clarification_llm(description, user_request):
    return _ollama_complete(CLARIFY_PROMPT.format(
        description=description,
        user_request=user_request or "",
    ))



def evaluate_code_llm(description, candidate_code, solution, test_cases):
    prompt = EVALUATION_PROMPT.format(
        description=description,
        candidate_code=candidate_code,
        solution=solution,
        test_cases=test_cases,
    )
    resp = _ollama_complete(prompt)

    # 1. Try to extract JSON from inside triple backticks (```
    code_block_match = re.search(
        r"```(?:json)?\s*({[\s\S]*?})\s*```",
        resp,
        re.IGNORECASE,
    )
    if code_block_match:
        json_str = code_block_match.group(1)
        try:
            return json.loads(json_str)
        except Exception as e:
            print("Error parsing JSON from code block:", e, "Output:", json_str)

    # 2. Fallback: grab the first { ... } outside
    match = re.search(r"\{[\s\S]*?\}", resp)
    if match:
        try:
            return json.loads(match.group(0))
        except Exception as e:
            print("Error parsing fallback JSON:", e, "Output:", match.group(0))

    print("Error parsing LLM eval JSON: No valid JSON found. Output was:", resp)
    return dict(
        correctness=0.0,
        efficiency=0.0,
        style=0.0,
        readability=0.0,
        overall_score=0.0,
        explanation="Failed to parse AI output.",
    )
