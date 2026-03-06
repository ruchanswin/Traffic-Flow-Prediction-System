import math
import heapq
from collections import deque

class Search:
    def __init__(self):
        self.nodes = {}
        self.edges = {}
        self.origin = None
        self.destinations = []

    def algoritm_selection(self, method):
        match method:
            case 'DFS':
                self.DFS()
            case 'BFS':
                self.BFS()
            case 'GBFS':
                self.GBFS()
            case 'Astar':
                self.Astar()
            case 'CUS1': 
                self.CUS1()
            case 'CUS2':
                self.CUS2()
            case _:
                print("Invalid method selected.")

    def DFS(self):
        path = [self.origin]
        dest = self.destinations
        visited = set()
        find_path = False

        while path:
            currentNode = path[-1]
            visited.add(currentNode)

            if currentNode in dest:
                find_path = True
                print(f"{currentNode} {len(path)}")
                print(" ".join(map(str, path)))
                break

            candidate_neighbors = []
            for key in self.edges:
                from_node, to_node = key
                if from_node == currentNode and to_node not in visited:
                    candidate_neighbors.append(to_node)

            found_neighbor = False
            for neighbor in candidate_neighbors:
                path.append(neighbor)
                found_neighbor = True
                break

            if not found_neighbor:
                path.pop()

        if not find_path:
            print("No path found")

    def BFS(self):
        if self.origin is None or not self.destinations:
            print("Origin or destinations not properly set.")
            return

        queue = deque([(self.origin, [self.origin])])
        visited = set()
        nodes_expanded = 0

        while queue:
            current, path = queue.popleft()
            if current in visited:
                continue
            visited.add(current)
            nodes_expanded += 1

            if current in self.destinations:
                print(f"{current} {len(path)}")
                print(" ".join(map(str, path)))
                print(f"Nodes expanded: {nodes_expanded}")
                return

            for (from_node, to_node), _ in self.edges.items():
                if from_node == current:
                    queue.append((to_node, path + [to_node]))

        print("No path found")
        print(f"Nodes expanded: {nodes_expanded}")

    def GBFS(self):
        def heuristic(node, goal):
            (x1, y1) = self.nodes[node]
            (x2, y2) = self.nodes[goal]
            return math.sqrt((x1 - x2)**2 + (y1 - y2)**2)

        frontier = []
        init_h = min(heuristic(self.origin, goal) for goal in self.destinations)
        heapq.heappush(frontier, (init_h, self.origin, [self.origin]))
        visited = set()

        while frontier:
            _, current, path = heapq.heappop(frontier)
            if current in visited:
                continue
            visited.add(current)

            if current in self.destinations:
                print(f"{current} {len(path)}")
                print(" ".join(map(str, path)))
                return

            for (from_node, to_node), _ in self.edges.items():
                if from_node == current and to_node not in visited:
                    h = min(heuristic(to_node, goal) for goal in self.destinations)
                    heapq.heappush(frontier, (h, to_node, path + [to_node]))

        print("No path found")

    def Astar(self):
        def heuristic(n):
            x1, y1 = self.nodes[n]
            return min(math.sqrt((x1 - self.nodes[g][0])**2 + (y1 - self.nodes[g][1])**2) for g in self.destinations)

        frontier = []
        heapq.heappush(frontier, (0, self.origin, [self.origin]))
        cost_so_far = {self.origin: 0}
        came_from = {self.origin: None}
        nodes_expanded = 0

        while frontier:
            _, current, path = heapq.heappop(frontier)
            nodes_expanded += 1

            if current in self.destinations:
                print(f"{current} {len(path)}")
                print(" ".join(map(str, path)))
                print(f"Nodes expanded: {nodes_expanded}")
                return

            for (from_node, to_node), cost in self.edges.items():
                if from_node == current:
                    new_cost = cost_so_far[current] + cost
                    if to_node not in cost_so_far or new_cost < cost_so_far[to_node]:
                        cost_so_far[to_node] = new_cost
                        priority = new_cost + heuristic(to_node)
                        heapq.heappush(frontier, (priority, to_node, path + [to_node]))
                        came_from[to_node] = current

        print("No path found.")
        print(f"Nodes expanded: {nodes_expanded}")

    def CUS1(self):
        start = self.origin
        dest = set(self.destinations)
        min_cost = {start: 0}
        came_from = {}
        frontier = [(0, start)]
        visited = set()

        while frontier:
            cost, currentNode = heapq.heappop(frontier)
            if currentNode in visited:
                continue
            visited.add(currentNode)

            if currentNode in dest:
                path = []
                while currentNode is not None:
                    path.append(currentNode)
                    currentNode = came_from.get(currentNode)
                path.reverse()
                print(f"{path[-1]} {len(path)}")
                print(" ".join(map(str, path)))
                return

            for (from_node, to_node), edge_cost in self.edges.items():
                if from_node == currentNode:
                    new_cost = cost + edge_cost
                    if to_node not in min_cost or new_cost < min_cost[to_node]:
                        min_cost[to_node] = new_cost
                        came_from[to_node] = currentNode
                        heapq.heappush(frontier, (new_cost, to_node))

        print("No path found.")

    def CUS2(self):
        def heuristic(node):
            x1, y1 = self.nodes[node]
            return min(math.sqrt((x1 - self.nodes[g][0])**2 + (y1 - self.nodes[g][1])**2) for g in self.destinations)

        nodes_expanded = 0

        def rbfs(node, path, g, f_limit, visited):
            nonlocal nodes_expanded
            nodes_expanded += 1

            if node in self.destinations:
                return path, True

            successors = []
            for (from_node, to_node), cost in self.edges.items():
                if from_node == node and to_node not in visited:
                    h = heuristic(to_node)
                    f = g + cost + h
                    successors.append((f, g + cost, to_node))

            if not successors:
                return None, False

            successors.sort()

            while successors:
                best_f, best_g, best_node = successors[0]
                if best_f > f_limit:
                    return None, False

                alternative_f = successors[1][0] if len(successors) > 1 else float('inf')

                visited.add(best_node)
                result, found = rbfs(best_node, path + [best_node], best_g, min(f_limit, alternative_f), visited)
                visited.remove(best_node)

                if found:
                    return result, True

                successors[0] = (float('inf'), best_g, best_node)
                successors.sort()

            return None, False

        visited = set([self.origin])
        path, found = rbfs(self.origin, [self.origin], 0, float('inf'), visited)
        if found:
            print(f"{path[-1]} {len(path)}")
            print(" ".join(map(str, path)))
            print(f"Nodes expanded: {nodes_expanded}")
        else:
            print("No path found")
            print(f"Nodes expanded: {nodes_expanded}")
