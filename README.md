# Sound Ripple: A Microphone-Driven Cellular Automaton

## 1. Introduction

This project turns live microphone sound into moving ripples on a grid. Each short window of audio is measured by its average absolute value. When the loudness crosses a threshold, that moment is treated as a new clap. A clap excites a few random cells in a Greenberg–Hastings cellular automaton. Excited cells spread to their four neighbours, then rest, so each clap grows into a diamond-shaped wave that fades at the edge of the grid.

The program is split into four modules taught in the course: signal input, signal analysis, the cellular automaton class, and a main loop that updates one Matplotlib window in real time. A live microphone is used instead of a dummy signal, so the grid responds while you clap. The main objective is to let a real person clap and see that sound become a visible ripple on the grid, in real time.

## 2. Background

A cellular automaton is a grid of cells. Each cell has a state, and every step the next state depends on the cell itself and its neighbours, using the same rule everywhere. This project uses the Greenberg–Hastings model (Greenberg and Hastings, 1978). It was proposed as a discrete model of excitable media, such as a wave of activity moving through tissue. Each cell has three states:

- 0, resting (calm)
- 1, excited
- 2, refractory (recovering)

An excited cell becomes refractory on the next step. A refractory cell then returns to rest. A resting cell becomes excited if at least one of its four neighbours (up, down, left, right) is excited. Because a cell must rest before it can be excited again, a disturbance travels outward as a wave and does not immediately bounce back. Two waves that meet can cancel. A wave that reaches the edge of the grid stops.

This “excite, then rest” behaviour is what makes a clap look like a ripple on water. The clap is only the first stimulus. After that, the wave is carried by the neighbourhood rule, not by the sound itself.

The course covered Python loops, functions, classes, modules and Matplotlib. The Greenberg–Hastings rule itself was not taught in the labs. It was added from this research. Reading live microphone audio with `sounddevice` was also not taught; the brief allows either a dummy real-time signal or a microphone, and this project uses the microphone.

## 3. Implementation

### 3.1 System Architecture

The program is four modules. `main.py` imports the others and runs the loop.

1. `signal_input.py` opens the microphone and returns the next window of samples.
2. `analysis.py` turns that window into a loudness value, and decides whether this window is a new clap.
3. `ripple_world.py` holds the grid as a `RippleWorld` class: `excite`, `step`, `neighbours`, and `show_image`.
4. `main.py` connects them: read a window, measure it, detect a clap, maybe excite the grid, then `step` and redraw. After listening ends, a second loop keeps stepping until the grid is all 0, or until a fade limit.

```text
microphone
    -> read_window (signal_input.py)
    -> measure, new_clap (analysis.py)
    -> excite / step / show_image (ripple_world.py)
    -> one Matplotlib window, updated each loop
```

### 3.2 Signal Processing

Audio comes from a live `sounddevice` input stream at 44100 Hz, one channel. Each call to `read_window` takes 2048 samples. Each sample is converted to a float and stored in a list, using a loop as taught in the course. This was not taught in the labs; it replaces the dummy signal.

```python
SAMPLE_RATE = 44100
WINDOW_SIZE = 2048

def read_window(stream):
    window, overflowed = stream.read(WINDOW_SIZE)
    samples_list = []
    for value in window:
        samples_list.append(float(value[0]))
    return samples_list
```

Loudness is the mean of the absolute values. A quiet room was about 0.006 to 0.008. A clap was about 0.05 to 0.25. The threshold is 0.025, between those two.

```python
def measure(window):
    total = 0
    for value in window:
        total = total + abs(value)
    return total / len(window)
```

A clap is a rising edge: the sound is loud now, and it was not loud in the previous window. That way one long sound counts as one clap, not as many.

```python
def new_clap(loud, threshold, past_loud):
    now_loud = loud > threshold
    clapped = now_loud and not past_loud
    return clapped, now_loud
```

### 3.3 Cellular Automata

`RippleWorld` builds a square list of lists. Every cell starts at 0. States are 0 resting, 1 excited, 2 refractory.

`neighbours` returns the four cells up, down, left and right, and ignores any position outside the grid, so waves stop at the edge.

```python
def neighbours(self, row, col):
    result = []
    for dr, dc in [(-1,0),(1, 0),(0,-1), (0,1)]:
        new_row = row + dr
        new_col = col + dc
        if 0 <= new_row < self.size and 0 <= new_col < self.size:
            result.append((new_row, new_col))
    return result
```

`step` writes every next state into `new_grid`, and only then replaces `self.grid`. If the old grid were changed during the same step, later cells would see neighbours that had already been updated, and the wave would be calculated wrongly.

```python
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
```

`excite` sets `count` random cells to 1.

```python
def excite(self, count):
    for change in range(count):
        row = random.randint(0, self.size - 1)
        col = random.randint(0, self.size - 1)
        self.grid[row][col] = 1
```

### 3.4 Interface Design

The mapping is: one new clap, then five random cells become excited. The loudness number itself does not change the colour or the speed. Only the rising edge starts a wave. After that, the neighbourhood rule moves the wave.

```python
clapped, now_loud = new_clap(loud, THRESHOLD, past_loud)
if clapped:
    world.excite(EXCITE_COUNT)
    print("CLAP!")
past_loud = now_loud

world.step()
world.show_image("live microphone")
```

`step` and `show_image` run on every listening loop, not only after a clap, so the wave keeps moving while the microphone is still open. When listening ends, another loop keeps stepping while any cell is not 0. If many claps fill the grid, waves can lock into a repeating stripe, so this second loop also stops after 80 extra steps.

The window is one Matplotlib figure. The first call creates it with `plt.ion()`, `imshow`, `cmap="Blues"`, `vmin=0`, `vmax=2`. Later calls only `set_data` on the same image and `plt.pause`, so the picture updates in place instead of opening a new window. Jupyter’s `clear_output` cannot clear a desktop window, which is why this version is used in `main.py`.

On the Blues scale, 0 is pale, 1 is mid blue, and 2 is darker, so the recovering edge of the wave looks darker than the excited front.

## 4. Results

The program was recorded from the desktop while the live microphone was open. The Matplotlib window starts white, because every cell is at rest. Each clap prints `CLAP!` in the terminal and excites a few cells. Those cells grow into diamond-shaped waves that move outward, then fade. After listening ends, the second loop keeps stepping until the grid is white again, or until the fade limit.

The screen recording for this project is here:

[sound-ripple-demo.mov](https://drive.google.com/file/d/1lCLhnD28W2YUUAPYGqmE8uPbEfwzmr-8/view?usp=share_link)

## 5. Reflection

The dummy signal could still make waves move, and that part worked well. What it lacked was randomness and, more importantly, feedback. The waves appeared on their own, so I could watch them, but I could not tell that they were a response to me. With a live microphone, a clap is my own action, and the grid reacts at that moment. That is what makes the project feel interactive.

The live microphone is less stable than the dummy signal. Speech and other background sound can also cross the threshold. If that sound lasts, or if someone claps many times in a row, the waves can become very long and lock into a repeating stripe, and the program would not stop by itself. The randomness that makes the interaction interesting is also what makes the detection less reliable. To stop the program from running forever, the fade loop now ends after 80 extra steps. A better later change would be to detect the repeating stripe and force those cells back to rest, so the wave can actually fade instead of being cut off.

Later I would also like the sound itself to shape the wave, not only to start it. Louder sound could excite more cells, so the wave looks stronger, and a longer sound could keep exciting cells for longer, so the wave travels further. That would make the picture richer, and it would also give clearer feedback than a single clap.

## 6. References

Greenberg, J. M. and Hastings, S. P. (1978) ‘Spatial Patterns for Discrete Models of Diffusion in Excitable Media’, *SIAM Journal on Applied Mathematics*, 34(3), pp. 515–523. doi: 10.1137/0134040.

