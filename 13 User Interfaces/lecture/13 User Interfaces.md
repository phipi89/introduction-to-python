# 13: User Interfaces

## TL;DR

- A command-line tool may be all you need.
- GUIs can be rendered natively, through a browser or in the terminal.

## ~~Graphical?~~ User Interface

Consider `uv add scipy`. A single command names the package and adds it to the project. A graphical interface would add little to a task like this.

Now consider a study in a hearing lab. A participant adjusts a sound until it resembles the tinnitus they hear. Sliders let them adjust the sound while listening. Here, a graphical interface is a sensible choise. In general, it's worth asking whether we need a GUI for a certain task, as it entails deciding what to show to a user, how to arange it, and how users know what to do.

In this lecture, we’ll build a tinnitus matcher in five ways.

## Command Line: argparse

If the frequency, bandwidth and volume are known in advance, we can specify them at startup. CLI tools are great for repeated use, inclusion into scripts and usage by coding agents.

```python
parser = argparse.ArgumentParser(description='Play a tinnitus matching sound.')
parser.add_argument('frequency', type=float, help='centre frequency in Hz')
parser.add_argument('--bandwidth', type=float, default=0, help='noise bandwidth in Hz; 0 for a pure tone')
parser.add_argument('--volume', type=float, default=5, help='output level from 0 to 20 percent')
args = parser.parse_args()

tone = Tone()
try:
    tone.play(args.frequency, args.bandwidth, args.volume)
    while True:
        time.sleep(1)
except KeyboardInterrupt:
    pass
finally:
    tone.stop()
```

## Terminal UI: Textual

A terminal can also support live interaction. `textual` is a library that brings interactive elements into the terminal. These remain accessible over SSH, but on the other hand, the terminal's character grid limits the graphics.

```python
class ToneApp(textual.app.App):
    tone = Tone()

    def compose(self):
        yield textual.widgets.Label('Frequency (Hz)')
        yield textual_slider.Slider(100, 8000, step=10, value=440)
        yield textual.widgets.Label('Bandwidth (Hz)')
        yield textual_slider.Slider(0, 4000, step=10)
        yield textual.widgets.Label('Volume (%)')
        yield textual_slider.Slider(0, 20, value=5)
        yield textual.widgets.Button('Play')

    @textual.on(textual_slider.Slider.Changed)
    def update_tone(self):
        frequency, bandwidth, volume = self.query(textual_slider.Slider)
        self.tone.configure(frequency.value, bandwidth.value, volume.value)

    @textual.on(textual.widgets.Button.Pressed)
    def toggle_playback(self, event: textual.widgets.Button.Pressed):
        self.tone.toggle()
        event.button.variant = 'primary' if self.tone.playing else 'default'

    def on_unmount(self):
        self.tone.stop()

if __name__ == '__main__':
    ToneApp().run()
```

## Notebook UI: ipywidgets

Jupyter notebooks support graphical interfaces through `ipywidgets`.

```python
tone = Tone()

frequency = ipywidgets.IntSlider(value=440, min=100, max=8000, step=10, description='Frequency (Hz)')
bandwidth = ipywidgets.IntSlider(min=0, max=4000, step=10, description='Bandwidth (Hz)')
volume = ipywidgets.IntSlider(value=5, min=0, max=20, description='Volume (%)')
button = ipywidgets.ToggleButton(description='Play')

def update_tone(_):
    tone.configure(frequency.value, bandwidth.value, volume.value)

for control in (frequency, bandwidth, volume):
    control.observe(update_tone, names='value')

button.observe(lambda _: tone.toggle(), names='value')
display(frequency, bandwidth, volume, button)
```

## Browser UI: FastAPI

We can also use the browser to display and arrange interactive controls, and connect to a Python backend with `FastAPI`. (It might seem like a lot of overhead, but many apps on your computer probably do exactly that, even if usually not with Python as the backend; see for example https://www.electronjs.org/).

```python
app = fastapi.FastAPI()
tone = Tone()

@app.get('/')
def page():
    return fastapi.responses.FileResponse('tone.html', media_type='text/html')

@app.post('/configure', status_code=204)
def configure(frequency: float, bandwidth: float, volume: float):
    tone.configure(frequency, bandwidth, volume)

@app.post('/toggle', status_code=204)
def toggle():
    tone.toggle()

@app.post('/stop', status_code=204)
def stop():
    tone.stop()

if __name__ == '__main__':
    try:
        uvicorn.run(app)
    finally:
        tone.stop()
```

```html
<form id="controls">
  <label>Frequency (Hz)
    <input name="frequency" type="range" min="100" max="8000" step="10" value="440">
  </label>
  <!-- Other sliders omitted -->
  <button type="button" id="play">Play</button>
</form>

<script>
  const button = document.querySelector('#play');
  button.addEventListener('click', () => {
    fetch('/toggle', { method: 'POST' });
  });
</script>
```

## Desktop UI: PySide6

Finally, we might favour a desktop window that offers familiar controls and fits naturally into the operating system. Qt provides a cross-platform toolkit for this approach, with `PySide6` as its Python binding.

```python
tone = Tone()
app = QtWidgets.QApplication([])
window = QtWidgets.QWidget(windowTitle='Tinnitus matcher')
layout = QtWidgets.QVBoxLayout(window)

def slider(name, low, high, default):
    control = QtWidgets.QSlider(QtCore.Qt.Orientation.Horizontal)
    control.setRange(low, high)
    control.setValue(default)
    layout.addWidget(QtWidgets.QLabel(name))
    layout.addWidget(control)
    return control

frequency = slider('Frequency (Hz)', 100, 8000, 440)
bandwidth = slider('Bandwidth (Hz)', 0, 4000, 0)
volume = slider('Volume (%)', 0, 20, 5)

button = QtWidgets.QPushButton('Play')
button.setCheckable(True)
layout.addWidget(button)

def update_tone():
    tone.configure(frequency.value(), bandwidth.value(), volume.value())

for control in (frequency, bandwidth, volume):
    control.valueChanged.connect(update_tone)

button.toggled.connect(tone.toggle)
app.aboutToQuit.connect(tone.stop)
window.show()
app.exec()
```
