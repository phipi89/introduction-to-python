# 11 Coding with LLMs II

## TL;DR

- Don't overthink it.
- Code is only one part of programming.

## Employing LLMs

There are three common ways to use LLMs for programming:

1. _Autocomplete_: You write the program; the model suggests continuations.
2. _Chatbots_: You describe a problem, then integrate generated solutions into your project.
3. _Coding agents_: You discuss intended outcome and delegate the rest. Agents can be integrated into IDEs or be standalone applications.

Personally, I find LLM-based autocomplete often just laggy enough to be more annoying than helpful. Chatbots can be useful for exploring ideas and understanding implementations, but copying, assembling, and testing their output is exactly what a computer should be able to do for us. Coding agents automate that interaction, though at the risk of losing track of the codebase's structure and implementation details.

## Harnesses

An _agent harness_ is software that connects a large language model to tools on your computer, allowing it to read and write files, run commands and inspect results. For this lecture, we will use _OpenCode_. It provides an interface for working with models from different providers. Many AI companies provide their own harnesses which typically enforce their own models.

Harnesses can be accessed through desktop applications, IDEs and terminal user interfaces. Since we always organise projects in dedicated directories, TUIs integrate naturally into this workflow: launching a harness from a project directory automatically establishes that project as its working context.

```bash
cd my-project
opencode # -c
```

OpenCode saves sessions in a database. A session can be resumed with `opencode -c`.

## Plan Before Building

When building a project yourself, you rarely know every requirement from the start. You discover what you need as you go (which is even how the industry agreed to do it: https://en.wikipedia.org/wiki/Agile_software_development). Writing extremely detailed prompts is counterproductive, as it may require knowledge you don't yet have, and can enforce poor approaches.

Instead, just describe the outcome you want. Avoid prescribing implementation details unless you have a good reason to. Start in _plan mode_, discuss and refine the proposed approach, and only then let the agent implement it.

Here are examples of how request can look like. Do not overthink the prompt, and don't spend time polishing the language. The strength of language models is precisely their ability to understand intentions, even when expressed in vague or imperfect language.

```prompt
I want to explore the CT scans in ./data/ from a Jupyter notebook. Make a CT class and maybe also CTs that is a collection of CT, that allow me to work with the scans etc.

manage this through uv and lets use python 3.15.

add a method to CT that segments bone based on a threshold. what kind of image filtering should we do to have clean results?

pls add CT.lowres
```

## More Than Writing Code

LLMs are familiar with many scientific and technical concepts. You can often use the established name of a concept instead of explaining every step yourself. This is not only easier, but actually reduces ambiguity and introducing conceptual mistakes.

For example, instead of describing how to calculate a transimpedance matrix, you might simply ask to add it.

```prompt
# :(
For each stimulating electrode, take the voltage changes measured at all recording electrodes relative to baseline, divide them by the applied stimulation current, and arrange the results in a matrix with recording electrodes as rows and stimulating electrodes as columns.

# :)
Add recording.transimpedance_matrix.
```

Agents can do more than writing Python code. Use them to organise, document, and operate other parts of the workflow:

```prompt
Commit the current state. Create a dev branch and …

write how we prepared the the scans into data_preparation.md.

Open the pngs in ./output/ as layers in PhotoCraft
```

The somewhat unfortunate takeaway is that __there is no special skill to coding with AI__. Use the default tools, describe what you want, and let the agent do the work.

## Hybrid Usage

This does not mean that all work should be delegated. Research shows that actively engaging with problems is more effective for learning than passively receiving solutions (https://doi.org/10.1073/pnas.1319030111). For scientific work, I find it particularly useful to let the agent implement reusable functionality while retaining direct control over data exploration and visualisation.

Suppose we want to explore a collection of ECG recordings. We can ask the agent to implement a class for loading recordings and exposing their data, then explore them ourselves in a notebook:

```python
%load_ext autoreload
%autoreload 3

# prompt: Create an ECG class for the recordings in ./data. Also add ECGs.load(dir). I explore signals and metadata in a notebook
ecg = ECGs.load("data/").random()

fig, ax = plt.subplots()
ax.plot(ecg.time, ecg.trace)

# prompt: Add ecg.beats
fig, ax = plt.subplots()
for beat in ecg.beats:
    ax.plot(beat.time, beat.trace, alpha=0.2)

# prompt: Fit a QRS model to each beat. Expose the fitted components as beat.Q|R|S, and make an iterator beat.QRS
beat = ecg.beats[0]

fig, ax = plt.subplots()
ax.plot(beat.time, beat.trace, label="Measured")
for component in beat.QRS:
    ax.plot(beat.time, component, label="Fitted")
ax.legend()
```

This way, we obtain a clean, reusable library while remaining in control of what to investigate and how to interpret the results. Remember to use autoreload magic, which makes newly implemented functionality seamlessly available.
