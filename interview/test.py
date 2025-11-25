import py_trees.display
from behavior_tree import build_tree, SessionContext

ctx = SessionContext("viz_session_py", "TreeTester")
tree = build_tree(ctx)

# This writes out behavior_tree.dot
py_trees.display.render_dot_tree(tree.root, name="behavior_tree")

# Try to render directly (auto-calls dot if available)
py_trees.display.render_dot_tree(tree.root, name="behavior_tree", render=True)  # Will create behavior_tree.png

print("behavior_tree.png created.")