import sounddevice as sd

SAMPLE_RATE = 44100
WINDOW_SIZE = 2048

def read_window(stream):
    window, overflowed = stream.read(WINDOW_SIZE)
    samples_list = []
    for value in window:
        samples_list.append(float(value[0]))
    return samples_list
