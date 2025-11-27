import heapq

class Pathfinder:
    def __init__(self, map_ref):
        self.map = map_ref

    def get_path(self, start_grid_pos, end_grid_pos):
        """
        A* Algorithm to find shortest path from start to end.
        Returns a list of tuples: [(x, y), (x, y), ...]
        """
        start_node = (start_grid_pos[0], start_grid_pos[1])
        end_node = (end_grid_pos[0], end_grid_pos[1])

        # Priority Queue stores (Cost, Node)
        # Cost = Distance from start + Estimated distance to end
        open_set = []
        heapq.heappush(open_set, (0, start_node))

        # Dictionary to keep track of where we came from
        came_from = {}
        
        # Cost to get to this node from start
        g_score = {start_node: 0}

        while open_set:
            # Get node with lowest score
            current = heapq.heappop(open_set)[1]

            if current == end_node:
                return self.reconstruct_path(came_from, current)

            for neighbor in self.get_neighbors(current):
                # Tentative g_score is current cost + 1 (since all steps cost 1)
                tentative_g_score = g_score[current] + 1

                if neighbor not in g_score or tentative_g_score < g_score[neighbor]:
                    # We found a better path to this neighbor!
                    came_from[neighbor] = current
                    g_score[neighbor] = tentative_g_score
                    
                    # f_score = g_score + heuristic (Manhattan distance)
                    f_score = tentative_g_score + self.heuristic(neighbor, end_node)
                    heapq.heappush(open_set, (f_score, neighbor))

        print(f"[Pathfinding] No path found from {start_node} to {end_node}")
        return [] # No path found

    def reconstruct_path(self, came_from, current):
        path = [current]
        while current in came_from:
            current = came_from[current]
            path.append(current)
        path.reverse() # Path is backwards, flip it
        return path

    def heuristic(self, a, b):
        # Manhattan Distance: |x1 - x2| + |y1 - y2|
        return abs(a[0] - b[0]) + abs(a[1] - b[1])

    def get_neighbors(self, node):
        neighbors = []
        x, y = node
        
        # Check Up, Down, Left, Right
        directions = [(0, -1), (0, 1), (-1, 0), (1, 0)]
        
        for dx, dy in directions:
            nx, ny = x + dx, y + dy
            
            # Check Map Bounds
            if 0 <= ny < len(self.map.map_data) and 0 <= nx < len(self.map.map_data[0]):
                # Check Solid - use same logic as TileMap (#' and '~' are solid)
                tile_char = self.map.map_data[ny][nx]
                if tile_char != '#' and tile_char != '~':  # Only non-solid tiles are passable
                    neighbors.append((nx, ny))
                    
        return neighbors