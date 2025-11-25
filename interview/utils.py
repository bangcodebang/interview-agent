import os, re

class FileUtils:
    @staticmethod
    def read_file(filepath):
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                return f.read(), None
        except Exception as e:
            return None, f"Error reading {filepath}: {e}"

class ValidationUtils:
    @staticmethod
    def extract_command(user_text):
        user_text = user_text.strip()
        if not user_text:
            return "unknown", ""
        parts = user_text.split(maxsplit=1)
        command = parts[0].lower()
        arg = parts[1] if len(parts) > 1 else ""
        if command in ["hint", "submit", "quit"]:
            return command, None
        if command == "clarify":
            return command, arg
        if command == "load":
            return command, arg
        return "unknown", user_text

class DisplayUtils:
    @staticmethod
    def print_header(msg):
        print("\n" + "=" * 80 + "\n" + f" {msg}".ljust(79) + "\n" + "=" * 80)
    @staticmethod
    def clear_screen():
        os.system('cls' if os.name == 'nt' else 'clear')

class InputHandler:
    @staticmethod
    def get_user_input(prompt):
        txt = input(prompt)
        return txt, None
def remove_think_blocks(text):
    """Remove all <think>...</think> blocks for polished user display."""
    return re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL).strip()