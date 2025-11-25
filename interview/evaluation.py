import ai_utils

class code_evaluator:
    @staticmethod
    def evaluate_submission(question, code):
        metrics = ai_utils.evaluate_code_llm(
            question['description'], code,
            question.get('expected_solution', ''), question.get('test_cases', '')
        )
        overall = metrics.get('overall_score', 0.0)
        return metrics, overall

    @staticmethod
    def determine_persona(overall_score, hints_used):
        if overall_score > 0.85:
            return "enthusiastic"
        elif hints_used > 1:
            return "coaching"
        else:
            return "neutral"
