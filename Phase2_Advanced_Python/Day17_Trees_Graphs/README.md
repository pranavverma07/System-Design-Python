# Day 17: Trees & Graphs

## Learning Objectives
By end of today you will:
- Build and traverse a Binary Tree and BST
- Implement BFS (Breadth-First Search) and DFS (Depth-First Search)
- Represent a Graph using adjacency list
- Find shortest paths with BFS
- Understand where trees and graphs appear in system design

---

## Trees

A tree is a hierarchical data structure with nodes connected by edges. Each node has at most one parent and zero or more children. The root has no parent.

### Binary Search Tree (BST) — Review + More Operations

```python
class TreeNode:
    def __init__(self, val):
        self.val   = val
        self.left  = None
        self.right = None


class BST:
    def __init__(self):
        self.root = None

    def insert(self, val):
        self.root = self._insert(self.root, val)

    def _insert(self, node, val):
        if not node:
            return TreeNode(val)
        if val < node.val:
            node.left  = self._insert(node.left, val)
        elif val > node.val:
            node.right = self._insert(node.right, val)
        return node

    # --- Traversals ---
    def inorder(self):    # Left → Root → Right (sorted order for BST)
        result = []
        def dfs(node):
            if node:
                dfs(node.left)
                result.append(node.val)
                dfs(node.right)
        dfs(self.root)
        return result

    def preorder(self):   # Root → Left → Right (used to clone a tree)
        result = []
        def dfs(node):
            if node:
                result.append(node.val)
                dfs(node.left)
                dfs(node.right)
        dfs(self.root)
        return result

    def postorder(self):  # Left → Right → Root (used to delete tree)
        result = []
        def dfs(node):
            if node:
                dfs(node.left)
                dfs(node.right)
                result.append(node.val)
        dfs(self.root)
        return result

    def level_order(self):   # Level by level (BFS)
        from collections import deque
        if not self.root:
            return []
        result = []
        queue  = deque([self.root])
        while queue:
            level     = []
            for _ in range(len(queue)):
                node = queue.popleft()
                level.append(node.val)
                if node.left:  queue.append(node.left)
                if node.right: queue.append(node.right)
            result.append(level)
        return result

    def height(self):
        def _h(node):
            if not node: return 0
            return 1 + max(_h(node.left), _h(node.right))
        return _h(self.root)


bst = BST()
for v in [5, 3, 7, 1, 4, 6, 8, 2]:
    bst.insert(v)

print("Inorder  (sorted):", bst.inorder())    # [1,2,3,4,5,6,7,8]
print("Preorder (clone):", bst.preorder())
print("Level order:", bst.level_order())
print("Height:", bst.height())
```

---

## Graphs

A graph is a set of nodes (vertices) connected by edges. Unlike trees, graphs can have cycles and any node can connect to any other.

**Types:**
- **Directed** — edges have direction (A → B does not imply B → A)
- **Undirected** — edges are bidirectional
- **Weighted** — edges have a cost/weight

**Representation:**
- **Adjacency List** — `{node: [neighbors]}` — efficient for sparse graphs
- **Adjacency Matrix** — `matrix[i][j] = weight` — efficient for dense graphs

```python
class Graph:
    def __init__(self, directed=False):
        self._adj      = {}   # adjacency list
        self._directed = directed

    def add_vertex(self, v):
        if v not in self._adj:
            self._adj[v] = []

    def add_edge(self, u, v, weight=1):
        self.add_vertex(u)
        self.add_vertex(v)
        self._adj[u].append((v, weight))
        if not self._directed:
            self._adj[v].append((u, weight))

    def neighbors(self, v):
        return [neighbor for neighbor, _ in self._adj.get(v, [])]

    def vertices(self):
        return list(self._adj.keys())

    def __repr__(self):
        lines = [f"Graph(directed={self._directed}):"]
        for v, edges in self._adj.items():
            neighbors = ", ".join(f"{u}(w={w})" for u, w in edges)
            lines.append(f"  {v} → [{neighbors}]")
        return "\n".join(lines)
```

---

## BFS — Breadth-First Search

BFS explores nodes level by level using a Queue. Used for **shortest path** in unweighted graphs.

```python
from collections import deque


def bfs(graph: Graph, start):
    """Visit all reachable nodes from start, level by level."""
    visited = set()
    queue   = deque([start])
    visited.add(start)
    order   = []

    while queue:
        node = queue.popleft()
        order.append(node)
        for neighbor in graph.neighbors(node):
            if neighbor not in visited:
                visited.add(neighbor)
                queue.append(neighbor)
    return order


def shortest_path(graph: Graph, start, end):
    """Find shortest path (fewest edges) from start to end using BFS."""
    if start == end:
        return [start]
    visited = {start}
    queue   = deque([(start, [start])])   # (current_node, path_so_far)

    while queue:
        node, path = queue.popleft()
        for neighbor in graph.neighbors(node):
            if neighbor == end:
                return path + [neighbor]
            if neighbor not in visited:
                visited.add(neighbor)
                queue.append((neighbor, path + [neighbor]))
    return []   # no path found


g = Graph()
for city in ["Mumbai", "Delhi", "Bangalore", "Chennai", "Hyderabad", "Kolkata"]:
    g.add_vertex(city)

connections = [
    ("Mumbai", "Delhi"), ("Mumbai", "Bangalore"),
    ("Delhi", "Kolkata"), ("Bangalore", "Chennai"),
    ("Bangalore", "Hyderabad"), ("Chennai", "Hyderabad"),
    ("Hyderabad", "Kolkata"),
]
for u, v in connections:
    g.add_edge(u, v)

print("BFS from Mumbai:", bfs(g, "Mumbai"))
print("Mumbai → Kolkata:", shortest_path(g, "Mumbai", "Kolkata"))
```

---

## DFS — Depth-First Search

DFS goes as deep as possible before backtracking. Used for: cycle detection, topological sort, finding all paths.

```python
def dfs(graph: Graph, start, visited=None):
    """Visit all reachable nodes from start using DFS."""
    if visited is None:
        visited = set()
    visited.add(start)
    path = [start]
    for neighbor in graph.neighbors(start):
        if neighbor not in visited:
            path.extend(dfs(graph, neighbor, visited))
    return path


def has_path(graph: Graph, start, end, visited=None):
    """Check if a path exists from start to end using DFS."""
    if visited is None:
        visited = set()
    if start == end:
        return True
    visited.add(start)
    for neighbor in graph.neighbors(start):
        if neighbor not in visited:
            if has_path(graph, neighbor, end, visited):
                return True
    return False


print("DFS from Mumbai:", dfs(g, "Mumbai"))
print("Path Mumbai→Kolkata:", has_path(g, "Mumbai", "Kolkata"))
print("Path Kolkata→Mumbai:", has_path(g, "Kolkata", "Mumbai"))  # undirected, so True
```

---

## Trees & Graphs in System Design

| Use Case | Structure | Algorithm |
|----------|-----------|-----------|
| File system (folders) | Tree | DFS traversal |
| Org chart, comments | Tree | BFS traversal |
| Social network connections | Undirected Graph | BFS (shortest path) |
| Web crawler (URL links) | Directed Graph | BFS |
| Routing (maps, GPS) | Weighted Graph | Dijkstra's algorithm |
| Task dependency (CI/CD) | DAG | Topological sort |
| Database index | BST / B-Tree | Binary search |
| Autocomplete | Trie (prefix tree) | DFS |

---

## Key Takeaways

1. **Tree** = hierarchical, no cycles; Binary Search Tree gives O(log n) search
2. **Traversals**: inorder (sorted), preorder (clone), postorder (delete), level-order (BFS)
3. **Graph** = nodes + edges, can have cycles; represented as adjacency list
4. **BFS** → shortest path (unweighted), level-by-level exploration
5. **DFS** → all paths, cycle detection, topological sort

---

## Exercises

See `exercises.py` for today's practice problems.

---

## Guided Practice (locked, one at a time)

Three progressive exercises for this day: warm-up, core, stretch. Each has a story, design questions to think about first, and hints revealed one by one. The next one unlocks only when your solution passes the checks.

```bash
cd Phase2_Advanced_Python/Day17_Trees_Graphs
python practice.py          # unlock / show the current exercise
python practice.py hint     # one hint at a time
python practice.py check    # run the checks
```

---

## Phase 2 Complete! 

You now have:
- Deep OOP foundation (Phase 1)
- Composition, SOLID, 6 Design Patterns
- Custom Data Structures + Tree/Graph algorithms

**Next: Phase 3 — Low Level Design. You will design real systems.**
