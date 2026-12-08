import numpy as np
import sounddevice as sd

RATE = 44_100

class Tone:
    def __init__(self):
        self._settings = (440, 0, 5)
        self._playing = False

    @property
    def playing(self):
        return self._playing

    def configure(self, frequency, bandwidth, volume):
        self._settings = (frequency, bandwidth, volume)
        if self._playing:
            self.play(*self._settings)

    def toggle(self):
        if self._playing:
            self.stop()
        else:
            self.play(*self._settings)

    def play(self, frequency, bandwidth, volume):
        self._settings = (frequency, bandwidth, volume)
        settings = np.nan_to_num(self._settings)
        frequency, bandwidth, volume = np.clip(settings, [100, 0, 0], [8000, 4000, 20])
        frequency = round(frequency)
        if bandwidth == 0:
            t = np.arange(RATE) / RATE
            samples = np.sin(2 * np.pi * frequency * t)
        else:
            noise = np.random.default_rng(0).standard_normal(RATE)
            spectrum = np.fft.rfft(noise)
            bins = np.fft.rfftfreq(RATE, 1 / RATE)
            spectrum[(np.abs(bins - frequency) > bandwidth / 2) | (bins == 0)] = 0
            samples = np.fft.irfft(spectrum)
            samples /= np.max(np.abs(samples))
        sd.play(samples * (volume / 100), RATE, loop=True)
        self._playing = True

    def stop(self):
        sd.stop()
        self._playing = False
