# session_manager.py
"""
session_manager.py
Utility for launching multiple interview sessions concurrently in separate threads.
"""

from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import List

from config import THREAD_POOL_SIZE, MAX_CONCURRENT_SESSIONS
from session import run_session
from utils import DisplayUtils

def run_multi(candidates: List[str]) -> None:
    """
    Spin up parallel AI interview sessions (one per candidate) with ThreadPoolExecutor.
    """
    if len(candidates) > MAX_CONCURRENT_SESSIONS:
        raise ValueError(f"Max {MAX_CONCURRENT_SESSIONS} concurrent sessions allowed.")

    DisplayUtils.print_header("🚀 Launching Multi-Session Interviewer")

    with ThreadPoolExecutor(max_workers=THREAD_POOL_SIZE) as pool:
        futures = {pool.submit(run_session, name): name for name in candidates}
        for future in as_completed(futures):
            candidate = futures[future]
            try:
                future.result()
                DisplayUtils.print_header(f"Session for {candidate} finished")
            except Exception as exc:
                DisplayUtils.print_header(f"{candidate} session error: {exc}")
