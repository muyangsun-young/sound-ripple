# Signal analysis: measure loudness and detect a new clap (rising edge)

def measure(window):
    total = 0
    for value in window:
        total = total + abs(value)
    return total / len(window)

def new_clap(loud, threshold, past_loud):
    now_loud = loud > threshold
    clapped = now_loud and not past_loud
    return clapped, now_loud