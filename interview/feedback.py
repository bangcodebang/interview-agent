from database import DatabaseManager
from utils import DisplayUtils

class feedback_generator:
    @staticmethod
    def print_report(session_id):
        db = DatabaseManager()
        DisplayUtils.print_header("Final Interview Feedback")
        turns = db.get_session_history(session_id)
        for turn in turns:
            print(f"\nTurn {turn.get('turn_number','?')} [{turn.get('turn_type','?')}]:\n{turn.get('content', '')}")
            if turn.get('ai_response'):
                print(f"AI: {turn['ai_response']}")
            if turn.get('metrics'):
                print(f"Metrics: {turn['metrics']}")
        print("\n==== End of report ====")
