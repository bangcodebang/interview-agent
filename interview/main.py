import argparse
import sys
from session import run_session
from session_manager import run_multi

def parse_args(argv):
    parser = argparse.ArgumentParser(description="AI Coding Interviewer")
    parser.add_argument("--name", nargs="+", required=True, help="Candidate name(s)")
    return parser.parse_args(argv)

def main():
    args = parse_args(sys.argv[1:])
    names = args.name
    if len(names) == 1:
        run_session(names[0])
    else:
        run_multi(names)

if __name__ == "__main__":
    main()
