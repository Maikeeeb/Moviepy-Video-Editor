# MoviePy Video Editor

A small desktop video editor built with Pygame/Pygame GUI and MoviePy.

> **Originally created in 2020** as one of my first larger Python projects (26 commits over
> May–December 2020). It later became the foundation for my automated Twitch clip
> compilation pipeline. This repository is a cleaned-up, refactored, and tested version of
> that original 2020 project.

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt -r requirements-dev.txt
```

## Run

```bash
python scripts\main.py
```

The app stores imported clips in `currentVideos/` and writes rendered output to
`finalVideos/`. Imported files are copied into the project instead of moved from
their original location.

## Test

```bash
python -m pytest
```

The configured test command enforces 90% coverage for the testable editor modules. The
interactive Pygame entry point, `scripts/main.py`, is excluded from coverage; its core
timeline, import, export, and path behavior is delegated to covered modules.
