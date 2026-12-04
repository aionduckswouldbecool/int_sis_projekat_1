from dataclasses import dataclass, field
from core.grid import Grid
from core.state import State
from core.path import Path
import random


@dataclass(slots=True)
class SearchStats:
    generated: int = 0  # initial state + all returned successors, including duplicates
    expanded: int = 0   # states whose successors were requested
    max_frontier: int = 0


@dataclass(slots=True)
class Agent:
    name: str
    stats: SearchStats = field(default_factory=SearchStats, init=False)

    def find_path(self, grid: Grid, start: State) -> Path | None:
        raise NotImplementedError


class ExampleAgent(Agent):
    def __init__(self):
        super().__init__('Example')

    def find_path(self, grid: Grid, start: State) -> Path | None:
        self.stats = SearchStats(generated=1, max_frontier=1)

        current = start
        nodes = [start]

        for _ in range(1000):
            if grid.is_goal(current):
                return Path(nodes)

            successors = grid.get_successors(current)

            self.stats.expanded += 1
            self.stats.generated += len(successors)

            if not successors:
                return None

            current = random.choice(successors)
            nodes.append(current)

        if grid.is_goal(current):
            return Path(nodes)

        return None


class DFSAgent(Agent):
    
    def __init__(self):
        super().__init__('DFS')

    def find_path(self, grid: Grid, start: State) -> Path | None:
        # find_path za DFS pretragu
        self.stats
        #raise NotImplementedError("DFS is a student exercise")


class BFSAgent(Agent):
    def __init__(self):
        super().__init__('BFS')

    def find_path(self, grid: Grid, start: State) -> Path | None:
        raise NotImplementedError('BFS is a student exercise.')


class AStar(Agent):
    def __init__(self):
        super().__init__('AStar')

    def find_path(self, grid: Grid, start: State) -> Path | None:
        raise NotImplementedError('A star is a student exercise.')


AGENTS = {'Example': ExampleAgent, 'DFS': DFSAgent, 'BFS': BFSAgent, 'AStar': AStar}


def create_agent(name: str) -> Agent:
    if name not in AGENTS:
        raise ValueError(f'Unknown agent {name!r}. Available: {", ".join(AGENTS)}')
    return AGENTS[name]()
