import random
import matplotlib.pyplot as plt
# Cellular automaton: a grid of cells that spread ripples when excited
class RippleWorld:
    def __init__(self, size):
        self.size = size
        self.grid = []
        for row in range(size):
            self.grid.append([0] * size )

    def display(self):
        for row in self.grid:
            line = ""
            for cell in row:
                if cell == 1:
                    line = line + " * "
                elif cell == 2:
                    line = line + " o "
                else:
                    line = line + " . "
            print(line)
    def neighbours(self, row, col):
        result = []
        for dr, dc in [(-1,0),(1, 0),(0,-1), (0,1)]:
            new_row = row + dr
            new_col = col + dc
            if 0 <= new_row < self.size and 0 <= new_col < self.size:
                result.append((new_row, new_col))
        return result

    def step(self):
        new_grid = []
        for row in range(self.size):
            new_row =[]
            for col in range(self.size):
                cell = self.grid[row][col]
                if cell == 1:
                    new_row.append(2)
                elif cell ==2:
                    new_row.append(0)
                else:
                    excited = False
                    for nr, nc in self.neighbours(row, col):
                        if self.grid[nr][nc] == 1:
                            excited = True
                    if excited:
                        new_row.append(1)
                    else:
                        new_row.append(0)
            new_grid.append(new_row)
        self.grid = new_grid 

    def excite(self, count):
        for change in range(count):
            row = random.randint(0, self.size - 1)
            col = random.randint(0, self.size - 1)
            self.grid[row][col] = 1

    def show_image(self, title):
        if not hasattr(self, "image"):
            plt.ion()
            self.fig = plt.figure(figsize=(5, 5))
            self.image = plt.imshow(self.grid, cmap="Blues", vmin=0, vmax=2)
            plt.title(title)
            plt.axis("off")
        else:
            self.image.set_data(self.grid)
        self.fig.canvas.draw_idle()
        plt.pause(0.001)