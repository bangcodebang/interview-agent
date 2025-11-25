DATABASE_PATH = "interview_logs.db"
OLLAMA_BASE_URL = "http://localhost:11434"
OLLAMA_MODEL = "deepseek-r1"
USE_AI_HINTS = True
MAX_HINTS_PER_QUESTION = 3
HINT_COOLDOWN = 5
TREE_TICK_RATE = 0.5
THREAD_POOL_SIZE = 4
MAX_CONCURRENT_SESSIONS = 5

PARAPHRASE_PROMPT = (
    "You are a coding interviewer. Paraphrase the following problem for clarity. Only output the improved prompt. Do NOT include your thought process.\n"
    "Problem:\n{description}\n"
    "Paraphrased:"
)
HINT_PROMPT = (
    "You are a helpful interviewer. The candidate is working on:\n{description}\n"
    "Their previous attempt:\n{latest_attempt}\n"
    "Hint history:\n{hint_history}\n"
    "Give a succinct, concrete next-step hint. Output only the hint."
)
CLARIFY_PROMPT = (
    "You are a supportive coding interviewer. The candidate needs clarification on this problem:\n"
    "{description}\nRequest:\n{user_request}\n"
    "Give a clear, polite one-sentence clarification."
)
EVALUATION_PROMPT = (
    "You are a strict code evaluator.\n\n"
    "Problem:\n{description}\n"
    "Candidate Submission:\n{candidate_code}\n"
    "Expected Solution:\n{solution}\n"
    "Test Cases:\n{test_cases}\n\n"
    "Evaluate correctness (0.0 to 1.0), efficiency, style, and readability (all 0.0 to 1.0). "
    "Respond ONLY in this JSON format (nothing outside these braces):\n"
    "{{\n"
    '  "correctness": float,\n'
    '  "efficiency": float,\n'
    '  "style": float,\n'
    '  "readability": float,\n'
    '  "overall_score": float,  # weighted average\n'
    '  "explanation": "short paragraph about your verdict"\n'
    "}}"
)


