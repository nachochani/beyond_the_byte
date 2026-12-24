
# Beyond the Byte

An automated audiovisual production pipeline for creating
short-form educational content about technology, history,
and the stories behind technological innovations.

## Project Overview

Beyond the Byte combines artificial intelligence, procedural
3D animation, and automated multimedia processing to produce
educational YouTube Shorts.

The main goal is to develop a scalable and reusable production
system while maintaining a consistent visual and audio identity.

## Project Goals

- Automate audiovisual content production.
- Create reusable 3D characters, props, and environments.
- Generate natural AI-powered narration.
- Automatically synchronize animations and subtitles.
- Automate music and sound effects integration.
- Minimize production costs.
- Maintain a consistent visual identity across episodes.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Automation and production pipeline |
| Blender | Procedural 3D modeling and animation |
| Kokoro TTS | AI voice generation |
| PyTorch | AI model execution |
| Faster Whisper | Transcription and word timestamps |
| FFmpeg | Video editing and audio processing |
| ASS | Dynamic subtitles |
| JSON | Episode configuration |
| Git and GitHub | Version control |

## Project Structure

    beyond-the-byte/
    |
    |-- animations/
    |-- assets/
    |   |-- audio/
    |   |   |-- music/
    |   |   |-- sfx/
    |   |-- characters/
    |   |-- environments/
    |   |-- maps/
    |   |-- props/
    |
    |-- episodes/
    |   |-- 001_bluetooth/
    |       |-- images/
    |       |-- renders/
    |       |-- episode.json
    |       |-- script.txt
    |       |-- narration.wav
    |       |-- timestamps.json
    |       |-- subtitles.ass
    |
    |-- generate_voice.py
    |-- generate_timestamps.py
    |-- generate_subtitles.py
    |-- assemble_video.py
    |-- assemble_episode.py
    |-- edit_video.py
    |-- requirements.txt
    |-- README.md
    |-- PROGRESS.md
    |-- .gitignore

## System Requirements

- Windows
- Python
- Blender 5.3
- FFmpeg and FFprobe
- Git
- Python virtual environment

## Environment Setup

Create and activate a virtual environment:

    python -m venv venv
    venv\Scripts\activate

Install dependencies:

    python -m pip install -r requirements.txt

The current development environment uses PyTorch 2.6.0
with CPU support for Kokoro TTS.

If necessary, reinstall the CPU version:

    python -m pip uninstall torch
    python -m pip install torch==2.6.0 --index-url https://download.pytorch.org/whl/cpu

Blender and FFmpeg must be installed separately.

## Production Workflow

### 1. Write the episode script

Create a script.txt file inside the episode directory.

### 2. Generate narration

    python generate_voice.py

### 3. Generate word timestamps

    python generate_timestamps.py

### 4. Create and render animations

Animations are created procedurally using Blender and Python.

Individual scenes are rendered as PNG image sequences
and assembled into video clips.

### 5. Assemble the episode

    python assemble_episode.py 001_bluetooth

### 6. Generate subtitles

    python generate_subtitles.py 001_bluetooth

### 7. Apply subtitles and background music

    python edit_video.py 001_bluetooth landing.mp3

Alternative music tracks can be selected through
command-line arguments.

### 8. Final post-production

- Sound effects
- Visual effects
- Lighting improvements
- Background environments
- Full HD rendering

These features are currently under development.

## Video Specifications

Development previews:

- Resolution: 540 x 960
- Aspect ratio: 9:16
- Frame rate: 30 FPS

Target production specifications:

- Resolution: 1080 x 1920
- Aspect ratio: 9:16
- Frame rate: 30 FPS

## Visual Identity

- Dark Navy: #0B0F19
- Blue: #2563EB
- Cyan: #22D3EE
- White: #F8FAFC

Visual style:

- Stylized 3D animation
- Technology-inspired environments
- Cinematic lighting
- Dynamic subtitles
- Educational documentary narration

## Audio Identity

- English narration
- Kokoro Michael voice (am_michael)
- Narration speed: 0.95
- Subtle electronic background music
- Contextual sound effects

## Episodes

| ID | Title | Status |
|---|---|---|
| 001 | Why Bluetooth Is Named After a Viking | Post-production |

## Repository Policy

This is a private project.

Generated videos, audio files, Blender files, virtual
environments, and temporary render files are excluded
from version control.

External media assets must comply with their respective
licenses.

## Development Status

The project is currently under active development.

See PROGRESS.md for the latest development status,
known issues, and planned improvements.

## Author

Ignacio Chañi

Beyond the Byte

The stories behind technology.

All rights reserved.
