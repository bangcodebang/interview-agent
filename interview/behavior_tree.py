# behavior_tree.py

import py_trees
from ai_utils import paraphrase_question, generate_hint_llm, generate_clarification_llm
from database import DatabaseManager
from evaluation import code_evaluator
from feedback import feedback_generator
from utils import DisplayUtils, InputHandler, FileUtils, ValidationUtils, remove_think_blocks

class SessionContext:
    def __init__(self, session_id, candidate_name):
        self.session_id = session_id
        self.candidate_name = candidate_name
        self.db = DatabaseManager()
        self.current_question = None
        self.metrics = None
        self.persona = "neutral"
        self.questions_answered = 0
        self.hints_used = 0
        self.attempts = []
        self.interview_complete = False

    def add_attempt(self, code):
        self.attempts.append(code)
    def get_latest_attempt(self):
        return self.attempts[-1] if self.attempts else None
    def get_hint_history_text(self):
        return ""
    def can_request_hint(self, cooldown):
        # This can implement real cooldown/limiting logic – stubbed out
        return True, 0

class FetchQuestion(py_trees.behaviour.Behaviour):
    def __init__(self, context, name="FetchQuestion"):
        super().__init__(name)
        self.ctx = context
    def update(self):
        
        if self.ctx.questions_answered >= 10:
            return py_trees.common.Status.FAILURE
        question = self.ctx.db.fetch_random_question()
        if not question: return py_trees.common.Status.FAILURE
        paraphrased = remove_think_blocks(paraphrase_question(question["description"]))
        self.ctx.current_question = question
        DisplayUtils.print_header(paraphrased)
        print("To submit code: load path/to/code.py, then type 'submit'. Or use: hint, clarify, quit.")
        return py_trees.common.Status.SUCCESS

class AskUser(py_trees.behaviour.Behaviour):
    def __init__(self, context, name="AskUser"):
        super().__init__(name)
        self.ctx = context
        self.input_handler = InputHandler()
    def update(self):
        print("AskUser update called")
        if not self.ctx.current_question: return py_trees.common.Status.FAILURE
        prompt = "\n💬 Your input > (hint, clarify, submit, quit, load <file.py>)\n"
        user_text, _ = self.input_handler.get_user_input(prompt)
        command, arg = ValidationUtils.extract_command(user_text)
        if command == "quit":
            
            self.ctx.interview_complete = True
            return py_trees.common.Status.FAILURE
        if command == "hint":
            print("AskUser returns RUNNING")
            hint = generate_hint_llm(self.ctx.current_question['description'], self.ctx.get_latest_attempt(), '')
            print(f"🤖 Hint: {remove_think_blocks(hint)}\n")
            return py_trees.common.Status.RUNNING
        if command == "clarify":
            print("AskUser returns RUNNING")
            clar = generate_clarification_llm(self.ctx.current_question['description'], arg)
            print(f"🤖 Clarification: {remove_think_blocks(clar)}\n")
            return py_trees.common.Status.RUNNING
        if command == "load":
            code, err = FileUtils.read_file(arg)
            if code:
                self.ctx.add_attempt(code)
                print(f"✅ Loaded code from: {arg}\nType 'submit' to evaluate.")
            else:
                print(err)
            print("AskUser returns RUNNING")
            return py_trees.common.Status.RUNNING
        if command == "submit":
            if not self.ctx.attempts:
                print("⚠️  No code loaded! Use: load path/to/code.py")
                return py_trees.common.Status.RUNNING
            return py_trees.common.Status.SUCCESS
        print("👉 Invalid command. Use hint, clarify, load <file.py>, submit, or quit.")
        return py_trees.common.Status.RUNNING

class Evaluate(py_trees.behaviour.Behaviour):
    def __init__(self, context, name="Evaluate"):
        super().__init__(name) ; self.ctx = context
    def update(self):
        code = self.ctx.get_latest_attempt()
        q = self.ctx.current_question
        if not code or not q: return py_trees.common.Status.FAILURE
        metrics, overall = code_evaluator.evaluate_submission(q, code)
        self.ctx.metrics = metrics
        self.ctx.persona = code_evaluator.determine_persona(overall, self.ctx.hints_used)
        print(f"\n--- Evaluation ---\n{metrics}\n")
        return py_trees.common.Status.SUCCESS

class LogTurn(py_trees.behaviour.Behaviour):
    def __init__(self, context, name="LogTurn"):
        super().__init__(name) ; self.ctx = context
    def update(self):
        q = self.ctx.current_question
        m = self.ctx.metrics or {}
        self.ctx.db.save_evaluation(
            self.ctx.session_id,
            q["question_id"],
            self.ctx.get_latest_attempt(),
            m.get("correctness", 0), m.get("efficiency", 0), m.get("style", 0),
            m.get("readability", 0), m.get("overall_score", 0), m.get("explanation", ""),
        )
        self.ctx.questions_answered += 1
        return py_trees.common.Status.SUCCESS

class AdjustPersona(py_trees.behaviour.Behaviour):
    def __init__(self, context, name="AdjustPersona"):
        super().__init__(name); self.ctx = context
    def update(self):
        DisplayUtils.print_header(f"Interviewer tone: {self.ctx.persona}")
        return py_trees.common.Status.SUCCESS

class ProvideFeedback(py_trees.behaviour.Behaviour):
    def __init__(self, context, name="ProvideFeedback"):
        super().__init__(name); self.ctx = context
    def update(self):
        if not self.ctx.interview_complete and self.ctx.questions_answered < 1:
            return py_trees.common.Status.FAILURE
        feedback_generator.print_report(self.ctx.session_id)
        self.ctx.db.update_session_status(self.ctx.session_id, "complete")
        return py_trees.common.Status.SUCCESS

def build_tree(ctx: SessionContext):
    root = py_trees.composites.Sequence("InterviewSession", memory=True)
    root.add_children([
        FetchQuestion(ctx),
        AskUser(ctx),
        Evaluate(ctx),
        LogTurn(ctx),
        AdjustPersona(ctx),
        ProvideFeedback(ctx),
    ])
    tree = py_trees.trees.BehaviourTree(root)
    return tree
