import time, uuid, py_trees
from behavior_tree import SessionContext, build_tree
from config import TREE_TICK_RATE
from database import DatabaseManager
from utils import DisplayUtils

def run_session(candidate_name: str):
    session_id = uuid.uuid4().hex[:12]
    context = SessionContext(session_id, candidate_name)
    DatabaseManager().create_session(session_id, candidate_name)
    DisplayUtils.print_header(f"🆕 New session {session_id} for {candidate_name}")
    tree = build_tree(context)
    try:
        while not context.interview_complete and tree.root.status != py_trees.common.Status.SUCCESS:
            print("Ticking tree...")
            tree.tick()
            print("After tick, tree status:", tree.root.status)
            time.sleep(TREE_TICK_RATE)
    except KeyboardInterrupt:
        print("\n🛑 Interview interrupted by user.")
    finally:
        DatabaseManager().update_session_status(session_id, "terminated")
        print("Session closed.")
