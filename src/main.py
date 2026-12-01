# Main program: microphone loudness excites a ripple cellular automaton

import time
import sounddevice as sd

from signal_input import SAMPLE_RATE, read_window
from analysis import measure, new_clap
from ripple_world import RippleWorld

# Grid size, clap threshold, and how many cells one clap excites
SIZE = 100
THRESHOLD = 0.025
EXCITE_COUNT = 5

# Empty grid, and remember whether the previous window was already loud
world = RippleWorld(SIZE)
past_loud = False

# After listening ends, keep stepping at most this many times so a locked stripe cannot run forever
fade_limit = 80
fade_step = 0

# Open the microphone. The stream closes by itself when this block ends.
with sd.InputStream(samplerate = SAMPLE_RATE, channels = 1) as stream:
    # Listen for 300 windows. Each window is read, measured, and may start a clap.
    for change in range(300):
        samples_list = read_window(stream)
        loud = measure(samples_list)
        clapped, now_loud = new_clap(loud, THRESHOLD, past_loud)
        if clapped:
            world.excite(EXCITE_COUNT)
            print("CLAP!")
        past_loud = now_loud

        # Move the wave one step and redraw, even when there was no clap
        world.step()
        print("loudness", round(loud, 4))
        world.show_image("live microphone")
        time.sleep(0.05)

    # Listening has ended. Keep stepping until the grid is all 0, or until the fade limit.
    while True:
        still = False
        for row in world.grid:
            for cell in row:
                if cell != 0:
                    still = True
        if not still:
            break
        if fade_step >= fade_limit:
            print("stopped after", fade_limit, "fade steps")
            break

        world.step()
        fade_step = fade_step + 1
        print("ripple fading")
        world.show_image("live microphone")
        time.sleep(0.15)