"""
Day 17 Exercises: Trees & Graphs
==================================
"""

from collections import deque


# =============================================================================
# Exercise 1: Binary Tree Operations (Easy)
# =============================================================================
# Build a general Binary Tree (NOT a BST — you can insert anywhere):
#   __init__(self, val)
#   All traversals: inorder, preorder, postorder, level_order
#   count_nodes(self) → total nodes
#   count_leaves(self) → nodes with no children
#   height(self) → height of tree
#   find(self, val) → returns True/False
#   mirror(self) → reverses the tree (swap left and right at every node)
#
# Build this tree manually:
#        1
#       / \
#      2   3
#     / \   \
#    4   5   6
#           /
#          7
#
# Test all operations.

# --- Your code here ---


# =============================================================================
# Exercise 2: File System Tree (Medium)
# =============================================================================
# Model a file system using a tree:
#
#   FileSystemNode(name, is_directory=True)
#   Properties:
#     children (list of FileSystemNode, only for directories)
#     size (for files, 0 for directories)
#
#   Methods:
#     add_child(self, node) → adds child (only if this node is a directory)
#     find(self, name)      → DFS search, returns node or None
#     total_size(self)      → recursive: sum of all file sizes under this node
#     list_all(self, indent=0) → prints tree structure like:
#                                / (root)
#                                  /docs
#                                    report.pdf (120KB)
#                                    notes.txt (5KB)
#                                  /images
#                                    photo.png (500KB)
#                                  readme.md (2KB)
#     files_only(self)      → returns list of all file nodes (DFS)
#     directories_only(self) → returns list of all directory nodes
#     path_to(self, name)   → returns path string like "/root/docs/report.pdf" or None
#
# Build a sample file system and test all operations.

# --- Your code here ---


# =============================================================================
# Exercise 3: Social Network Graph (Medium)
# =============================================================================
# Model a social network (undirected graph):
#
#   SocialNetwork:
#     add_user(name)
#     add_friendship(user1, user2)
#     friends_of(user) → list of friends
#     mutual_friends(user1, user2) → list of common friends
#     is_connected(user1, user2) → True if any path exists
#     degrees_of_separation(user1, user2) → shortest path length (BFS)
#     recommend_friends(user) → friends-of-friends not already friends
#     most_connected_user() → user with most friends
#
# Add 8 users and several friendships. Test:
#   Mutual friends, degrees of separation, friend recommendations.

# --- Your code here ---


# =============================================================================
# Exercise 4: Dependency Resolver (Hard)
# =============================================================================
# Build a dependency resolver using a Directed Acyclic Graph (DAG):
# (like package managers: npm, pip)
#
#   DependencyGraph:
#     add_package(name)
#     add_dependency(package, depends_on)  → package needs depends_on first
#     install_order(self)                  → topological sort (packages in install order)
#     has_cycle(self)                      → returns True if circular dependency exists
#     dependencies_of(package)             → all packages needed (transitive)
#     dependents_of(package)               → packages that need this one
#
# Test with:
#   Package A depends on B, C
#   Package B depends on D
#   Package C depends on D, E
#   Package D has no dependencies
#   Package E has no dependencies
#
# Install order should have D, E before B, C before A.
# Test cycle detection with: X depends on Y, Y depends on X.

# --- Your code here ---


# =============================================================================
# SOLUTIONS
# =============================================================================

"""
# ---- Solution 1 ----

class TreeNode:
    def __init__(self, val):
        self.val   = val
        self.left  = None
        self.right = None

def count_nodes(root):
    if not root: return 0
    return 1 + count_nodes(root.left) + count_nodes(root.right)

def count_leaves(root):
    if not root: return 0
    if not root.left and not root.right: return 1
    return count_leaves(root.left) + count_leaves(root.right)

def height(root):
    if not root: return 0
    return 1 + max(height(root.left), height(root.right))

def find(root, val):
    if not root: return False
    if root.val == val: return True
    return find(root.left, val) or find(root.right, val)

def inorder(root):
    if not root: return []
    return inorder(root.left) + [root.val] + inorder(root.right)

def level_order(root):
    if not root: return []
    q, result = deque([root]), []
    while q:
        level = []
        for _ in range(len(q)):
            node = q.popleft()
            level.append(node.val)
            if node.left:  q.append(node.left)
            if node.right: q.append(node.right)
        result.append(level)
    return result

def mirror(root):
    if root:
        root.left, root.right = root.right, root.left
        mirror(root.left)
        mirror(root.right)


root = TreeNode(1)
root.left  = TreeNode(2)
root.right = TreeNode(3)
root.left.left  = TreeNode(4)
root.left.right = TreeNode(5)
root.right.right = TreeNode(6)
root.right.right.left = TreeNode(7)

print("Inorder:", inorder(root))
print("Level order:", level_order(root))
print("Nodes:", count_nodes(root))
print("Leaves:", count_leaves(root))
print("Height:", height(root))
print("Find 7:", find(root, 7))
print("Find 9:", find(root, 9))
mirror(root)
print("After mirror, level order:", level_order(root))
"""

"""
# ---- Solution 3 ----

class SocialNetwork:
    def __init__(self):
        self._graph = {}

    def add_user(self, name):
        if name not in self._graph:
            self._graph[name] = set()

    def add_friendship(self, u1, u2):
        self.add_user(u1); self.add_user(u2)
        self._graph[u1].add(u2)
        self._graph[u2].add(u1)

    def friends_of(self, user):
        return list(self._graph.get(user, set()))

    def mutual_friends(self, u1, u2):
        return list(self._graph[u1] & self._graph[u2])

    def is_connected(self, u1, u2):
        visited = set()
        def dfs(current):
            if current == u2: return True
            visited.add(current)
            for f in self._graph.get(current, []):
                if f not in visited and dfs(f): return True
            return False
        return dfs(u1)

    def degrees_of_separation(self, u1, u2):
        if u1 == u2: return 0
        visited = {u1}
        queue   = deque([(u1, 0)])
        while queue:
            user, dist = queue.popleft()
            for f in self._graph.get(user, []):
                if f == u2: return dist + 1
                if f not in visited:
                    visited.add(f)
                    queue.append((f, dist + 1))
        return -1

    def recommend_friends(self, user):
        friends   = self._graph.get(user, set())
        fof       = set()
        for f in friends:
            fof |= self._graph.get(f, set())
        return list(fof - friends - {user})

    def most_connected_user(self):
        return max(self._graph, key=lambda u: len(self._graph[u]))


sn = SocialNetwork()
for u in ["Alice", "Bob", "Charlie", "Diana", "Eve", "Frank", "Grace", "Henry"]:
    sn.add_user(u)

friendships = [("Alice","Bob"), ("Alice","Charlie"), ("Bob","Diana"), ("Bob","Eve"),
               ("Charlie","Eve"), ("Diana","Frank"), ("Eve","Grace"), ("Grace","Henry")]
for u, v in friendships:
    sn.add_friendship(u, v)

print("Alice's friends:", sn.friends_of("Alice"))
print("Mutual (Alice, Bob):", sn.mutual_friends("Alice", "Bob"))
print("Degrees Alice→Henry:", sn.degrees_of_separation("Alice", "Henry"))
print("Recommend for Alice:", sn.recommend_friends("Alice"))
print("Most connected:", sn.most_connected_user())
"""

"""
# ---- Solution 4 ----

class DependencyGraph:
    def __init__(self):
        self._graph    = {}  # package → list of dependencies
        self._incoming = {}  # for cycle detection

    def add_package(self, name):
        if name not in self._graph:
            self._graph[name]    = []
            self._incoming[name] = 0

    def add_dependency(self, package, depends_on):
        self.add_package(package)
        self.add_package(depends_on)
        self._graph[package].append(depends_on)
        self._incoming[depends_on] += 1

    def install_order(self):
        # Kahn's algorithm (topological sort)
        in_deg  = self._incoming.copy()
        queue   = deque([p for p, d in in_deg.items() if d == 0])
        result  = []
        while queue:
            pkg = queue.popleft()
            result.append(pkg)
            for dep in self._graph.get(pkg, []):
                in_deg[dep] -= 1
                if in_deg[dep] == 0:
                    queue.append(dep)
        if len(result) != len(self._graph):
            raise ValueError("Circular dependency detected!")
        return result[::-1]  # reverse: dependencies first

    def has_cycle(self):
        try:
            self.install_order()
            return False
        except ValueError:
            return True

    def dependencies_of(self, package, visited=None):
        if visited is None: visited = set()
        result = []
        for dep in self._graph.get(package, []):
            if dep not in visited:
                visited.add(dep)
                result.append(dep)
                result.extend(self.dependencies_of(dep, visited))
        return result


dg = DependencyGraph()
dg.add_dependency("A", "B")
dg.add_dependency("A", "C")
dg.add_dependency("B", "D")
dg.add_dependency("C", "D")
dg.add_dependency("C", "E")

print("Install order:", dg.install_order())
print("A needs:", dg.dependencies_of("A"))
print("Has cycle:", dg.has_cycle())

dg2 = DependencyGraph()
dg2.add_dependency("X", "Y")
dg2.add_dependency("Y", "X")
print("Cycle graph has cycle:", dg2.has_cycle())
"""
