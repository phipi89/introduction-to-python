# 14: Speed Up

## TL;DR

- Optimise only when the need arises.
- Identify bottlenecks with *tqdm* and *timeit*.

## Speed Up Coding

In this lecture, we look at how to efficiently obtain results in programming. We view this from the perspective of this course's target audience, where coding typically means processing data, visualisation, automation etc. for your own work. The situation is different when developing a production ready library for others, but that's outside our scope.

Programming consists of writing and executing code. Typically, a programmer spends hours writing code that runs in seconds. To achieve results quickly, priority should be given to efficient code creation.

Modern IDEs offer a range of tools that make writing code faster and more reliable. Language servers analyse code and provide helpful information such as auto-completion and function signatures. Linters highlight issues like unused variables or missing imports. Code formatters take care of stylistic consistency, e.g., when writing long function calls.

- Language Servers: Reduce back-and-forth with the documentation.
- Linters: Highlight bugs before execution.
- Code formatters: Auto-correct code layout.

### Premature Optimisation

Writing high-performance code requires effort, and the best approach to speeding up the work is to suppress the urge to optimise code execution.

- _Step 1: Write code without worrying about execution time._ It very often runs fast enough not to bother you.
- _Step 2: For execution times in the range of minutes: Embrace the Pomodoro Technique_ (https://en.wikipedia.org/wiki/Pomodoro_Technique) or read your emails.
- _Step 3:_ When execution time becomes an issue: _Only improve specific bottlenecks._

## Identifying the bottleneck

The benefit of code optimisation depends on how much time the code takes to run. For example, optimising code by a factor of 1000 could be very important if it reduces processing time from one hour to four seconds, but completely irrelevant if it improves performance from 10 milliseconds to 10 microseconds.

Below, we generate a noise signal with 100 million elements. When we start the execution, we have no way of knowing whether it will take 10 seconds or an hour to complete. `tqdm` is a great tool for providing instant feedback on how long a piece of code takes to run. We can wrap any iterable to get a nicely formatted progress bar that estimates the total duration.

```python
import random
from tqdm.auto import tqdm


# how long will it run?
noise = [random.random() for _ in range(100_000_000)]


# wrap any iterable in `tqdm` to get a live progress bar
noise = [random.random() for _ in tqdm(range(100_000_000))]

# 42%|███████████               | 42319747/100000000 [00:05<00:07, 7424736.03it/s]
```

However, code is usually longer than one line. How can you tell which parts are the bottleneck? In the next example, we again create a noise signal and compute a moving average from it. Which of these steps slows down our code? The built-in module `timeit` is very helpful to assess the performance of a line of code by running it several times and providing statistics on the execution time. In notebooks, you can use the _line_magic_ `%timeit`.

```python
# which line is costly?

noise = [random.random() for _ in range(10_000)]
moving_average = [sum(noise[i : i + 100]) / 100 for i in range(len(noise) - 100)]



# use `timeit` to find out

%timeit noise = [random.random() for _ in range(10_000)]
%timeit moving_average = [sum(noise[i : i + 100]) / 100 for i in range(len(noise) - 100)]

# 379 μs ± 3.32 μs per loop (mean ± std. dev. of 7 runs, 1,000 loops each)
# 4.94 ms ± 58.2 μs per loop (mean ± std. dev. of 7 runs, 100 loops each)
```

Code that spans multiple lines can either be wrapped in a function call, or we can use the cell magic `%%timeit` that times all code inside a cell.

## Solving Solved Problems

Lets assume we need to extract labelmaps from a repository of 30'000 2D binary masks. We roll up our sleeves and write a function to do this:

```python
def connected_components_labels(mask):
    labels = np.zeros_like(mask, int)
    nx, ny = mask.shape
    neighbors = [(1, 0), (-1, 0), (0, 1), (0, -1)]
    current_label = 0
    for x in range(nx):
        for y in range(ny):
            if mask[x, y] and labels[x, y] == 0:
                current_label += 1
                stack = [(x, y)]
                labels[x, y] = current_label
                while stack:
                    i, j = stack.pop()
                    for dx, dy in neighbors:
                        ii, jj = i + dx, j + dy
                        if (
                            0 <= ii < nx
                            and 0 <= jj < ny
                            and mask[ii, jj]
                            and labels[ii, jj] == 0
                        ):
                            labels[ii, jj] = current_label
                            stack.append((ii, jj))
    return labels
```

![Cell output](media/14%20labelmap.png)

It took me about half an hour to come up with this algorithm. Perhaps you use a coding AI and get it running in two minutes. Processing the repository then takes about an hour.

How to make this faster? __Rely on the work of others!__ Both scikit-image and OpenCV have ready-made functions for computing label maps. Using these not only saves time on implementation, but also greatly increases the chances that the algorithm is efficiently implemented.

Below, we can see a comparison of the homegrown algorithm and the scikit-image implementation. The latter is around 50 times faster. This version is also much less likely to have bugs and implements other features, such as different connectivity maps.

```python
%timeit labels = connected_components_labels(mask)
# 127 ms ± 3.59 ms per loop (mean ± std. dev. of 7 runs, 10 loops each)

%timeit labels = skimage.measure.label(mask, connectivity=1)
# 2.74 ms ± 174 μs per loop (mean ± std. dev. of 7 runs, 100 loops each)
```

## Resolution

Digital data has explicit resolution, and resolution directly affects speed. A plotting library may take seconds to render ten million points but only milliseconds for a thinly sampled subset. For exploratory work, downsampling is therefore another simple but powerful technique.

When code must be validated or visualised at full detail, resolution can simply be increased again. During development, working with reduced data often makes interactive workflows far smoother.

Below, we illustrate this for plotting a signal. Defining a `slice` object makes switching between resolutions straightforward.

```python
import plotly.graph_objects as go
import numpy as np


fig = go.Figure()

# 162 ms
selection = slice(None, None, 100)

# 1.91 s
selection = slice(None, None, 1)

t = np.linspace(0, np.pi * 2, 10_000_000)
y = np.sin(t)
fig.add_scatter(x=t[selection], y=y[selection])

fig.show()
```

## Faster Code

Optimising code should only be the final step and is rarely necessary. Here, we visit three common ways to speed up code: Caching elements that are used multiple times, running code in parallel and improving the code's logic.

### Multiprocessing

Python runs in a single thread. On a modern computer, it can therefore use only a few percent of the available multicore CPU's full performance. Running code in parallel on multiple cores can significantly speed up computation.

Below, we revisit the 30'000 masks from the previous example. Processing and saving them to files takes about three minutes on my machine.

To parallelise this process, the high-level library `joblib` is ideal (joblib is based on the built-in `multiprocessing`, but provides a simpler interface). This library enables the creation of a `processor` that distributes `tasks` across all available cores.

```python
import pathlib
from joblib import Parallel, delayed


# list of 30'000 file paths
mask_paths = sorted(pathlib.Path('../../resources', 'masks').glob('*.npy'))


def task(path):
    mask = np.load(path)
    labels = skimage.measure.label(mask, connectivity=1)
    np.save(pathlib.Path('../../resources', 'labels', path.stem), labels)


for path in mask_paths:
    task(path)
```

```python
# ---------------
# serial execution
for path in mask_paths:
    task(path)


# ------------------
# parallel execution
executor = Parallel(
    n_jobs=-1,       # all cores
    backend='loky',  # use separate taskes
)

tasks = (delayed(task)(p) for p in mask_paths)
executor(tasks)
```

Observe: When constructing `tasks`, we cannot directly write `task(p)`, because that would cause each task to execute immediately. Instead, tasks can be wrapped in `joblib`s `delayed`, so that they are only executed once `executor` schedules them for parallel processing.

With this setup, the processing runs in parallel (in my case, on eight CPU cores). One might naively assume that the code would run in about 20 seconds. However, this is not the case. New delays are encountered because a lot of reading and writing is performed to the file system. Ultimately, we achieve a speed increase of around twofold.

#### Caveats

__Performance rarely scales linearly with the number of cores.__ Serial work, waiting for I/O, and coordination between workers can limit the speedup.
__Interdependent tasks are hard to parallelise.__ For our purposes, the complexity of implementing exchange of intermediate results is rarely worth the gains.

### Caching

Another issue with a simple solution is when some work is carried out repeatedly.

Below, we compute a moving average of a video by iteratively combining three successive frames. Python provides a convenient decorator `functools.cache`, which stores the return value for each set of arguments.

```python
from functools import cache
import imageio.v3 as iio


#    with caching:  4.2s (1.2s on second run)
# without caching: 12.3s
@cache
def frame(n):
    return iio.imread('../../surgery.mp4', index=n)


moving_average = []
for i in range(1, 99):
    moving_average.append((frame(i - 1) + frame(i) + frame(i + 1)) / 3)
```

#### Caveats

__Caching keeps results in RAM__, which can quickly become problematic when the functions return large objects.
A single full HD video frame is about 6 MB. Caching __3 minutes of video__ (~32 GB) __can already completely exhaust the available memory__.

### Logic speedup

This final category concerns the logical structure of the code itself. Unfortunately, here we have to actually think.

In the moving-average example, the straightforward approach retrieves the same frames multiple times. A more efficient strategy processes the video in a single pass and keeps only the frames needed for the next step. This code runs with the same speed as the cached example, but with substantially smaller memory load.

```python
moving_average = []

first, second = frame(0), frame(1)
for i in range(2, 100):
    third = frame(i)
    moving_average.append((first + second + third) / 3)
    first, second = second, third
```

## Wrap Up

Performant code in itself is not a goal, but a tool that can be used where appropriate. My workflow recommendations are:

- Become proficient with your IDE.
- Start with simple, readable code.
- Use existing libraries.
- Reduce data size during development.
- Optimise code only when everything above is not enough.
