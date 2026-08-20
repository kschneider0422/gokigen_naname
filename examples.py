from gokigen_naname import GokigenNaname

dims = (5, 5)
givens = {(0, 2): 1, (0, 4): 1,
          (1, 0): 1, (1, 1): 2, (1, 3): 2,
          (2, 0): 0, (2, 2): 3, (2, 4): 2,
          (3, 3): 2, (3, 4): 2, (3, 5): 2,
          (4, 0): 0, (4, 1): 3,
          (5, 1): 0, (5, 3): 0, (5, 5): 1}

G = GokigenNaname(dims, givens)
G.board.plot()
G.solve()
G.solutions[0].plot()