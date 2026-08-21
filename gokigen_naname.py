from copy import deepcopy
import matplotlib.pyplot as plt
import matplotlib.lines as mlines
import matplotlib.patches as patches


'''
Rules:
   
Gokigen Naname is played on a rectangular grid in which numbers in circles 
appear at some of the intersections on the grid.

The object is to draw diagonal lines in each cell of the grid, such that the 
number in each circle equals the number of lines extending from that circle. 
Additionally, it is forbidden for the diagonal lines to form an enclosed loop. 
Unlike many similar puzzles, such as Hashiwokakero, a single network of lines 
is not required.

https://en.wikipedia.org/wiki/Gokigen_Naname
    
'''


class Board:
    
    def __init__(self, dims=(5, 5), givens=None):
        self.dims = dims
        self.givens = {} if givens is None else deepcopy(givens)
        self.cells = {(r, c): None for r in range(dims[0]) 
                      for c in range(dims[1])}
        self.nodes = {(r, c): None for r in range(dims[0] + 1) 
                      for c in range(dims[1] + 1)}
        self.edges = {_: [] for _ in self.nodes.keys()}
        self.empty = set(self.cells.keys())
        self.locked = set()
        
    def __str__(self):
        out = []
        for row in range(2 * self.dims[0] + 1):
            row_chars = []
            if row % 2 == 0:
                for col in range(2 * self.dims[1] + 1):
                    if col % 2 == 0:
                        tup = (row // 2, col // 2)
                        char = ' ' if tup not in self.givens else str(self.givens[tup])
                        row_chars.append(char)
                    else:
                        row_chars.append('-')
            else:
                for col in range(2 * self.dims[1] + 1):
                    if col % 2 == 1:
                        tup = ((row - 1) // 2, (col - 1) // 2)
                        char = ' ' if self.cells[tup] is None else self.cells[tup]
                        row_chars.append(char)
                    else:
                        row_chars.append('|')
            out.append(''.join(row_chars))
        return '\n'.join(out)
                
        
    __repr__ = __str__
        
    def add_given(self, coords, val):
        self.nodes[coords] = val
        
    def add_edge(self, coords, direction):
        self.cells[coords] = direction
        self.empty.discard(coords)
        r, c = coords
        p, q = [(r, c + 1), (r + 1, c)] if direction == '/' else [(r, c), (r + 1, c + 1)]
        self.edges[p].append(q)
        self.edges[q].append(p)
        
    def copy(self):
        
        new = Board(self.dims, self.givens)
        new.cells = deepcopy(self.cells)
        new.nodes = deepcopy(self.nodes)
        new.edges = deepcopy(self.edges)
        new.empty = deepcopy(self.empty)
        new.locked = deepcopy(self.locked)
        
        return new
    
    def children(self):
        
        left, right = [self.copy(), self.copy()]
        cell = min(self.empty)
        left.add_edge(cell, '/')
        right.add_edge(cell, '\\')
        
        return [left, right]
        
    def no_loops(self):
        
        pool = set(_ for _ in self.edges.keys() if len(self.edges[_]) > 0)
        rep = pool.pop()
        to_check = {rep}
        component = {}
        visited = set()
        while len(to_check) > 0:
            current = to_check.pop()
            new = set(self.edges[current])
            to_check |= new - visited
            component[current] = self.edges[current]
            visited.add(current)
            if len(to_check) == 0:
                V = len(component.keys())
                E = sum(len(_) for _ in component.values()) // 2
                if E >= V:
                    return False
                if len(pool) == 0:
                    return True
                rep = pool.pop()
                to_check = {rep}
                component = {}
                visited = set() 
        
    def check_givens(self):
        restart = True
        while restart is True:
            restart = False
            for node, val in self.givens.items():
                if node in self.locked:
                    continue
                current_edges = len(self.edges[node])
                r, c = node
                nbrs = {(r - 1, c - 1),
                        (r - 1, c),
                        (r, c - 1),
                        (r, c)}
                possible_edges = nbrs & self.empty
                if current_edges > val or current_edges + len(possible_edges) < val:
                    print(current_edges, val, node)
                    for no, nolist in self.edges.items():
                        print(no, nolist)
                    return False
                if current_edges == val or current_edges + len(possible_edges) == val:
                    for edge in possible_edges:
                        score = 0
                        nr, nc = edge
                        if nr < r:
                            score += 1
                        if nc < c:
                            score += 1
                        if current_edges == val:
                            score += 1
                        score = score % 2
                        slash = '\\' if score == 0 else '/'
                        self.add_edge((nr, nc), slash)
                    restart = True
                    self.locked.add(node)
                    break
        return True
    
    def plot(self):
        rows, cols = self.dims
        fig, ax = plt.subplots()
        fig.set_size_inches(rows, cols)
        ax.set_aspect(1)
        ax.axis('off')
        ax.set_xlim([-25, 100 * cols + 25])
        ax.set_ylim([-25, 100 * rows + 25])
    
        # draw background grid
        for row in range(rows + 1):
            if row == 0 or row == rows:
                c = '#000000' # black
                z = 5
            else:
                c = '#cccccc' # light gray
                z = 0
            xs = [0, cols * 100]
            ys = [row * 100, row * 100]
            line = mlines.Line2D(xs, ys, color = c, zorder = z)
            ax.add_line(line)     
        for col in range(cols + 1):
            if col == 0 or col == cols:
                c = '#000000' # black
                z = 5
            else:
                c = '#cccccc' # light gray
                z = 0
            xs = [col * 100, col * 100]
            ys = [0, rows * 100]
            line = mlines.Line2D(xs, ys, color = c, zorder = z)
            ax.add_line(line)
    
        # Put numbers in cells
        for cell, val in self.givens.items():
            row, col = cell
            ax.text(100 * col, 100 * rows - 100 * row, 
                    val, size = 18, 
                    horizontalalignment = 'center',
                    verticalalignment = 'center',
                    zorder = 10)
            circ = patches.Circle((100 * col, 
                                   100 * rows - 100 * row),
                                  20, edgecolor='#000000', 
                                  facecolor = '#ffffff', 
                                  fill=True,
                                  zorder=5)
            ax.add_patch(circ)
            
        # slants
        for start, ends in self.edges.items():
            for end in ends:
                if start > end:
                    continue
                xs = [start[1] * 100, end[1] * 100]
                ys = [100 * rows - 100 * start[0], 100 * rows - 100 * end[0]]
                line = mlines.Line2D(xs, ys, color = c, zorder = 3, lw=3)
                ax.add_line(line)
                

        return fig
                            
                        
            
class GokigenNaname:
    def __init__(self, dims=(5, 5), givens=None):
        self.dims = dims
        if givens is None:
            givens = {}
        self.givens = deepcopy(givens)
        self.board = Board(dims, givens)
        self.solutions = []

    def solve(self, max_sols=2):
        G = self.board.copy()
        if G.check_givens() is False:
            return
        if G.no_loops() is False:
            return
        stack = [G]
        while len(stack) > 0:
            current = stack.pop()
            left, right = current.children()
            if (
                (left.check_givens() is True)
                and (left.no_loops() is True)
            ):
                if len(left.empty) == 0:
                    self.solutions.append(left)
                else:
                    stack.append(left)
            if (
                (right.check_givens() is True)
                and (right.no_loops() is True)
            ):
                if len(right.empty) == 0:
                    self.solutions.append(right)
                else:
                    stack.append(right)
            if max_sols > 0 and len(self.solutions) >= max_sols:
                break


