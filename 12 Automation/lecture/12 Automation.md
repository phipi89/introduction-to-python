# 12: Automation

## TL;DR

- Many applications accept scripts.
- Run command-line tools from Python with subprocess.
- Give your own scripts a command-line interface.
- Use SSH to work on remote devices.

## Repeatability and Simplicity

In research and development, collecting data in well-defined and repeatable ways is essential. Software can help by actively controlling equipment and passively recording measurements. We'll look at examples of automating tasks and working with dedicated devices.

## Example 1: Automate Workflows

Many GUI-based applications expose a Python backend and can be driven by script files. Examples include the medical imaging platform _3D Slicer_ and the 3D graphics suite _Blender_.

_Scenario:_ In a longitudinal study you routinely process pre‑ and postoperative CT images. This requires you to open each dataset in Slicer, import both volumes, and register them manually. This setup step can be automated:

```python
#prepare_volumes.py

import slicer
import Elastix
import pathlib


# load images
preop_path  = pathlib.Path('preop.nrrd').resolve().as_posix()
postop_path = pathlib.Path('postop.nrrd').resolve().as_posix()

preop_volume = slicer.util.loadVolume(preop_path)
postop_volume = slicer.util.loadVolume(postop_path)
```

```python
# register images
output_transform = slicer.mrmlScene.AddNewNodeByClass(
    'vtkMRMLTransformNode', 'Postop_to_Preop'
)

Elastix.ElastixLogic().registerVolumes(
    fixedVolumeNode = preop_volume,
    movingVolumeNode = postop_volume,
    parameterFilenames = ['rigid.txt'],
    outputVolumeNode = None,
    outputTransformNode = output_transform
)

postop_volume.SetAndObserveTransformNodeID(output_transform.GetID())
```

Then, you can:

```bash
"/path/to/Slicer" --python-script prepare_volumes.py
```

The way different programs expose programmatic access varies widely. Blender, for example, includes a `Scripting` workspace that logs the Python commands corresponding to each action performed in the user interface. This makes it straightforward to automate operations in code.

## Example 2: CLI Tools via `subprocess`

_Scenario:_ You have a µCT segmentation as a `trimesh.Trimesh` object, which you need to simplify before you can further process it. The tool _Instant Meshes_ produces excellent results but lacks a dedicated Python library. But it does expose a command‑line interface, so we can write our own wrapper in Python that calls the program via `subprocess`. (To find out how to interface via the command line, we can always have a look at `<path to executable> -h`).

```python
import subprocess
import tempfile
import trimesh
from pathlib import Path


def remesh_in_instant_meshes(mesh: trimesh.Trimesh, n_vertices: int = 0):
    executable = '/Applications/Instant Meshes.app/Contents/MacOS/Instant Meshes'

    with tempfile.TemporaryDirectory() as td:
        inp = Path(td) / 'in.obj'
        out = Path(td) / 'out.obj'
        mesh.export(inp)

        args = [executable, inp]
        if n_vertices:
            args += ['-v', str(n_vertices)]
        args += ['-o', out]

        subprocess.run(
            args, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
        )
        return trimesh.load_mesh(out)
```

## Example 3: Become a CLI Tool

_Scenario:_ Your lab already uses a Bash script to run a series of acoustic measurements. Before each run, you want to play a short tone so the operator can check that the speaker is working.

It is straight forward to make Python scripts accessible from the command line. Python provides the built-in module `argparse` to define and read command-line arguments.

```python
# tone.py

import argparse
import numpy as np
import sounddevice as sd

parser = argparse.ArgumentParser(description='Play a sine wave.')
parser.add_argument('frequency', type=float, help='Frequency in Hz')
parser.add_argument('--duration', type=float, default=1.0,
                    help='Duration in seconds')
args = parser.parse_args()

sample_rate = 44100
t = np.arange(int(sample_rate * args.duration)) / sample_rate
signal = 0.1 * np.sin(2 * np.pi * args.frequency * t)

sd.play(signal, sample_rate)
sd.wait()
```

Your existing lab script can now simply add:

```bash
uv run python tone.py 1000 --duration 2
```

Parsing arguments serves two purposes: first, we can specify parameters at runtime instead of hardcoding them in our Python script. Second, we provide a simple interface for other programs to call our script and integrate it into larger workflows.

## Example 4: Remote Devices

_Scenario:_ Your sensors are connected to a Raspberry Pi at the test bench. You want to inspect live measurements from your laptop without unplugging anything or connecting a monitor to the Pi. Run JupyterLab on the Pi and access it through an SSH tunnel.

In many experimental setups, it is useful to have a dedicated computer that stays connected to your hardware and can run experiments independently of your personal computer.

Small single-board computers such as the Raspberry Pi are well suited for this purpose. Depending on the model, they provide GPIO pins, USB, Wi-Fi and Ethernet.

You can run JupyterLab on a device without a screen or keyboard and access it from your own computer. This requires two steps. First, you connect to the device via SSH:

```bash
ssh -L 8888:127.0.0.1:8888 your-user@your-pi.local
```

The -L option enables port forwarding. It makes JupyterLab, which is running on port 8888 on the Raspberry Pi, accessible through port 8888 on our own computer. This allows us to open JupyterLab in our local browser as if it were running on our own computer.

Then, we can (install and) start Jupyter.

```bash
uv run jupyter lab --ip=127.0.0.1 --port=8888 --no-browser
```

You can now work with JupyterLab as usual, but your Python code runs on the Raspberry Pi instead of your own computer. Keep the SSH session open while you work. This setup is useful for:

- prototyping code with live plots
- checking the progress of a running task
- convenient file upload and download
