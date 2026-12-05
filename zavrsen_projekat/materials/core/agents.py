from dataclasses import dataclass, field
from core.grid import Grid
from core.state import State
from core.path import Path
import random
from collections import deque
import heapq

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
        self.stats = SearchStats(generated=1, max_frontier=1)

        # stek parcijalnih putanja: (poslednje stanje, cela putanja)
        stek = [(start, [start])]
        visited = set()

        while stek:
            # azuriranje maksimalne velicine granice za statistiku
            if len(stek) > self.stats.max_frontier:
                self.stats.max_frontier = len(stek)

            # uzimanje poslednjeg dodatog elementa sa steka
            current, path = stek.pop()

            # ako smo ovo stanje vec obradili, preskoci ga
            if current in visited:
                continue
            visited.add(current)

            # provera da li smo stigli do cilja
            if grid.is_goal(current):
                return Path(path)

            # ako nismo, uzimamo naslednike
            successors = grid.get_successors(current)
            self.stats.expanded += 1
            self.stats.generated += len(successors)

            # obrnutim redosledom, da prvi naslednik (gore) bude prvi na redu
            for i in reversed(successors):
                if i not in visited:
                    stek.append((i, path + [i]))

            # ako se stek isprazni, cilj nije nadjen
        return None


    #raise NotImplementedError("DFS is a student exercise")


class BFSAgent(Agent):
    def __init__(self):
        super().__init__('BFS')

    def find_path(self, grid: Grid, start: State) -> Path | None:
        self.stats = SearchStats(generated=1, max_frontier=1)

        # lista cvorova sadrzi startni cvor (uz putanju do njega)
        lista = deque([(start, [start])])
        visited = {start}

        # dokle god je lista cvorova neprazna
        while lista:
            # uklanja se cvor sa pocetka liste
            current, path = lista.popleft()

            # ispituje se da li je ciljni
            if grid.is_goal(current):
                return Path(path)

            # ako nije, uzimamo njegove sledbenike
            successors = grid.get_successors(current)
            self.stats.expanded += 1
            self.stats.generated += len(successors)

            # sledbenici se dodaju u odgovarajucem redosledu na KRAJ liste
            for s in successors:
                if s not in visited:
                    visited.add(s)
                    lista.append((s, path + [s]))

            self.stats.max_frontier = max(self.stats.max_frontier, len(lista))

        # ako se lista isprazni, cilj nije nadjen
        return None
        #raise NotImplementedError('BFS is a student exercise.')


class AStar(Agent):
    def __init__(self):     # AKO JE HEURISTIKA DOBRA OVAJ NACIN PRETRAGE UVEK DAJE OPTIMALNO RESNJE
        super().__init__('AStar')

    def find_path(self, grid: Grid, start: State) -> Path | None:
        self.stats = SearchStats(generated = 1, max_frontier= 1)
        goals = list (grid.get_positions(grid.goals))

        def procena ( state: State ) -> int:
            # zbur rastojanja svake kutije do njoj najblizeg cilja
            return sum(
                min(grid.manhattan(b, g) for g in goals)
                for b in grid.get_positions(state.boxes))

        def cena (putanja: list) -> int:
            #kumulativna cena = cena putanje (broj potez) + procena do cilja
            return (len(putanja) - 1) + procena(putanja[-1])

        redni_broj = 0 # pri jednakoj ceni prednost ima ranije dodata putanja
        # lista pracijalnjih putanja jedna putanja duzine 0 (startni cvor)

        lista = [(cena([start]), redni_broj, [start])]
        obradjeno = set() # ponovljena stanja

        # dok god je lista parcijalnih putanja neprazna
        while lista:
            #uklanja se putanja sa pocetka liste

            _,_, putanja = heapq.heappop(lista)
            zadnji = putanja[-1]

            if zadnji in obradjeno:
                continue
            obradjeno.add(zadnji)

            # ako putanja dostize ciljni cvor, pretraga je zavrsena

            if grid.is_goal(zadnji):
                return Path(putanja)

            successors = grid.get_successors(zadnji)
            self.stats.expanded += 1
            self.stats.generated += len(successors)

            # za svakog sledbenika formia se noa parcijalna putaja
            for s in successors:
                if s in obradjeno:
                    continue
                nova = putanja + [s]
                redni_broj += 1
                # nove putanje se dodaju u listu koja je sortirana rstuce
                heapq.heappush(lista, (cena(nova), redni_broj, nova))

            self.stats.max_frontier = max(self.stats.max_frontier, len(lista))

        # ako se lista isprazni, resenje ne post
        return None


        #raise NotImplementedError('A star is a student exercise.')


AGENTS = {'Example': ExampleAgent, 'DFS': DFSAgent, 'BFS': BFSAgent, 'AStar': AStar}


def create_agent(name: str) -> Agent:
    if name not in AGENTS:
        raise ValueError(f'Unknown agent {name!r}. Available: {", ".join(AGENTS)}')
    return AGENTS[name]()
