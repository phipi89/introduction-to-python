# 12 Exercises: Automation

## Task 01

In the lecture, we wrapped a command-line tool using `subprocess`. Here you will do the same for `ffmpeg`, which is widely used for video conversion and compression (you need to install it on your system).

A typical command to create a widely compatible video (e.g., for slideshow presentations on unknown hardware) is:

```bash
ffmpeg -i input.avi -c:v libx264 -preset slow  -profile:v high -level:v 4.0 -pix_fmt yuv420p -crf 22 -codec:a aac output.mp4
```

1. Write a Python function `np_to_video` that accepts a NumPy ndarray of shape `(n, width, height, 3)` and `dtype=np.uint8`(representing a video with n rgb frames); exports this to a temporary high resolution video file and converts the video with ffmpeg via `subprocess`.
2. Create a short animation (e.g. a line moving across the screen) of shape (125, 320, 240, 3) and export it to ensure your function works.
3. Turns out that there is actually `ffmpeg-python`. Lession learned: First check wether a library exists before implementing something yourself. Ask an AI to rewrite your function using `ffmpeg-python` and use `timeit` to check how much slower / faster your implementation is.

## Task 02

Extend `tone.py` from the lecture to accept:

- `--waveform sine|square|triangle`, defaulting to sine.
- `--output FILE.wav` to save the waveform instead of playing it.

As in Lecture 03, declare the dependencies using inline script metadata, add a shebang that runs the script with uv, and make the file executable. Test that it runs directly, without activating a virtual environment:

```python
./tone.py 412 --duration 2 --waveform triangle
```

## Task 03

Solve this with an AI agent. You are provided `fake_recorder.py`. Wrap the recorder to become controllable via REST: `GET /status`, `POST /start | /stop`.

Serve a simple HTML page that displays the status and has start and stop buttons. Test the interface by creating a few recordings.
