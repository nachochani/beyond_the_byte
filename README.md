# Beyond the Byte

A bilingual audiovisual production pipeline for creating short-form educational content about technology, history, and the stories behind technological innovations.

## Project Overview

Beyond the Byte combines artificial intelligence, procedural 3D animation, acoustic analysis, and automated multimedia processing to produce educational short-form videos in English and Spanish.

The project aims to build a scalable and reusable production system while maintaining a consistent visual and audio identity and minimizing production costs.

The production pipeline supports centralized execution, shared animation rendering, language-specific synchronization, automatic dependency tracking, and incremental production.

## Project Goals

- Automate audiovisual content production.
- Produce English and Spanish versions of each episode.
- Create reusable 3D characters, props, and environments.
- Generate natural AI-powered narration.
- Automatically synchronize narration, animations, and subtitles.
- Integrate contextual ambience and sound effects.
- Reuse existing production assets whenever possible.
- Minimize production costs and unnecessary computation.
- Maintain consistent visual and audio identities across episodes.

## Channels

| Language | Channel |
|---|---|
| English | BeyondTheByteEN |
| Spanish | BeyondTheByteES |

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Production automation and orchestration |
| Blender 5.3 | Procedural 3D modeling and animation |
| Qwen3-TTS | Primary AI narration engine |
| Kokoro TTS | Alternative lightweight narration engine |
| PyTorch | AI model execution |
| Faster Whisper | Speech recognition and word-level timestamps |
| NumPy | Acoustic analysis |
| SoundFile | Audio processing |
| num2words | Numerical text normalization |
| FFmpeg | Video assembly and audio processing |
| FFprobe | Multimedia validation |
| ASS | Dynamic subtitles and word highlighting |
| JSON | Episode configuration and production metadata |
| Git and GitHub | Version control |

## Core Features

### Bilingual Production

- English and Spanish narration.
- Independent scripts and timestamps for each language.
- Language-specific scene synchronization.
- Shared 3D animation assets.
- Independent final video outputs.

### Narration

Two supported voice engines:

- Qwen3-TTS: primary narration engine with custom voice references.
- Kokoro TTS: lightweight alternative for faster narration generation.

Two narrator profiles are available:

- Storyteller: documentary-style narration.
- Explorer: energetic and curiosity-driven narration.

### Speech Synchronization

- Word-level speech recognition.
- Automatic alignment with the original script.
- Text normalization and transcription correction.
- Acoustic silence detection.
- Automatic timestamp refinement.
- Alignment and refinement reports.
- Optional manual subtitle corrections.

### Video Production

- Automated Blender rendering.
- PNG frame recovery and reuse.
- Shared animation clips across languages.
- Automatic scene duration adjustment.
- Preview and Full HD production modes.
- Dynamic subtitles with active word highlighting.
- Multimedia validation.

### Audio Production

- Contextual environmental ambience.
- Procedurally generated sound effects.
- Scene-relative audio positioning.
- Configurable volume and fades.
- Audio clipping protection.
- Independent audio timelines for each language.

### Incremental Production

The production coordinator tracks dependencies and reuses existing files when possible.

Narration metadata includes SHA-256 hashes of the script, voice configuration, engine implementation, reference audio, and generated narration.

Subsequent production stages use file modification times to determine whether regeneration is required.

## Project Structure

Simplified project structure:

    beyond-the-byte/
    |
    |-- animations/
    |   |-- render_animation.py
    |
    |-- assets/
    |   |-- audio/
    |   |   |-- ambience/
    |   |   |-- sfx/
    |   |-- characters/
    |   |-- environments/
    |   |-- maps/
    |   |-- props/
    |   |-- voices/
    |       |-- en/
    |       |   |-- storyteller/
    |       |   |-- explorer/
    |       |-- es/
    |           |-- storyteller/
    |           |-- explorer/
    |
    |-- episodes/
    |   |-- 001_bluetooth/
    |       |-- episode.json
    |       |-- storyboard.json
    |       |-- audio.json
    |       |-- renders/
    |       |   |-- full_hd/
    |       |-- en/
    |       |   |-- script.txt
    |       |   |-- narration.wav
    |       |   |-- voice_metadata.json
    |       |   |-- timestamps.json
    |       |   |-- aligned_timestamps.json
    |       |   |-- alignment_report.json
    |       |   |-- refined_timestamps.json
    |       |   |-- refinement_report.json
    |       |   |-- timeline.json
    |       |   |-- subtitles.ass
    |       |   |-- output/
    |       |       |-- preview/
    |       |       |-- full_hd/
    |       |-- es/
    |           |-- Same language-specific structure
    |
    |-- voice_engines/
    |   |-- kokoro_engine.py
    |   |-- qwen_engine.py
    |
    |-- tests/
    |-- generate_voice.py
    |-- generate_timestamps.py
    |-- align_script.py
    |-- refine_timestamps.py
    |-- generate_subtitles.py
    |-- generate_timeline.py
    |-- assemble_video.py
    |-- assemble_episode.py
    |-- generate_sfx.py
    |-- mix_ambience.py
    |-- edit_video.py
    |-- render_episode.py
    |-- requirements.txt
    |-- README.md
    |-- PROGRESS.md
    |-- .gitignore

Generated multimedia files and local environments are not necessarily present in the Git repository.

## System Requirements

- Windows
- Python 3.11.9
- Blender 5.3
- FFmpeg and FFprobe available in PATH
- Git
- Montserrat ExtraBold font
- Python virtual environments
- Sufficient local storage for models and rendered frames

The current implementation uses a Windows-specific Blender executable path configured in render_episode.py.

## Environment Setup

The project uses separate Python environments to avoid dependency conflicts between the two narration engines.

### Main Production Environment

    python -m venv venv
    venv\Scripts\activate
    python -m pip install -r requirements.txt

The existing Kokoro environment uses PyTorch 2.6.0 with CPU support.

Additional production dependencies include Faster Whisper, NumPy, SoundFile, and num2words.

### Qwen Narration Environment

The Qwen engine runs in a separate environment named venv_qwen.

The tested environment uses:

- Python 3.11.9
- PyTorch 2.8.0
- TorchAudio 2.8.0
- Qwen TTS
- Qwen3-TTS-12Hz-1.7B-Base

The current Qwen implementation generates narration using CPU inference and float32 precision.

Voice reference audio must be available locally before generating custom narration.

The complete reproducible dependency configuration for both environments is maintained separately from generated models and multimedia assets.

## Production Workflow

### 1. Prepare the Episode

Each episode requires:

- episode.json: general episode configuration.
- storyboard.json: scene order and language-specific triggers.
- audio.json: ambience and sound effect configuration.
- en/script.txt: English narration script.
- es/script.txt: Spanish narration script.
- Blender source files for the required scenes.

### 2. Run the Production Coordinator

Generate both languages in preview quality:

    python render_episode.py 001_bluetooth --language all --quality preview

Generate both languages in Full HD:

    python render_episode.py 001_bluetooth --language all --quality full_hd

Generate only the English version:

    python render_episode.py 001_bluetooth --language en

Generate only the Spanish version:

    python render_episode.py 001_bluetooth --language es

### Production Arguments

| Argument | Supported Values |
|---|---|
| episode | Episode directory identifier |
| --language | en, es, all |
| --quality | preview, full_hd |
| --voice | storyteller, explorer |
| --engine | qwen, kokoro |
| --force | Force language-specific production stages |
| --force-render | Force Blender rendering |
| --reuse-voice | Explicitly reuse existing narration |

The default configuration uses English, preview quality, the Storyteller profile, and Qwen.

The --reuse-voice option is intended for explicitly adopting or reusing existing narration. Previously unregistered narration cannot have its original voice configuration independently verified.

### Internal Production Stages

1. Validate project files and configuration.
2. Generate or reuse narration.
3. Generate word-level timestamps.
4. Align transcription with the original script.
5. Refine timestamps using acoustic analysis.
6. Generate dynamic subtitles.
7. Generate language-specific scene timelines.
8. Render shared Blender animations.
9. Convert rendered frames into video clips.
10. Assemble each language-specific episode.
11. Mix narration, ambience, and sound effects.
12. Generate final subtitled videos.

### Output Files

English:

    episodes/001_bluetooth/en/output/preview/episode_final.mp4
    episodes/001_bluetooth/en/output/full_hd/episode_final.mp4

Spanish:

    episodes/001_bluetooth/es/output/preview/episode_final.mp4
    episodes/001_bluetooth/es/output/full_hd/episode_final.mp4

## Video Specifications

| Specification | Preview | Full HD |
|---|---|---|
| Resolution | 540 x 960 | 1080 x 1920 |
| Aspect ratio | 9:16 | 9:16 |
| Frame rate | 30 FPS | 30 FPS |
| Video codec | H.264 | H.264 |
| Container | MP4 | MP4 |

## Visual Identity

- Dark Navy: #0B0F19
- Blue: #2563EB
- Cyan: #22D3EE
- White: #F8FAFC

Visual style:

- Stylized 3D animation.
- Technology-inspired environments.
- Cinematic lighting.
- Atmospheric particles and energy effects.
- Dynamic subtitles.
- Cyan active-word highlighting.
- Educational documentary storytelling.

## Audio Identity

- English and Spanish narration.
- Custom Storyteller and Explorer voice profiles.
- Contextual environmental ambience.
- Subtle sound effects.
- Narration-focused audio mixing.

Background music is not required by the current production workflow.

## Episodes

| ID | Title | Status |
|---|---|---|
| 001 | Why Bluetooth Is Named After a Viking | Bilingual production completed |
| 002 | The Story Behind the QR Code | Planned |

## Production Benchmark

Episode 001 was used to validate the initial bilingual production pipeline.

| Test | Total Time |
|---|---|
| Initial coordinated preview production | 57 seconds |
| Cached preview production | 15 seconds |
| Full HD production using existing animations | 81 seconds |

These benchmarks reuse previously generated narration and rendered animation assets. They do not represent production times from scratch.

## Current Limitations

- New 3D animations still require manual development.
- Blender is launched for each scene during validation.
- Most production stages use modification-time-based caching.
- Acoustic timestamp refinement may require manual review.
- Changing narration may require updating storyboard triggers.
- Existing animation text is not automatically localized.
- Generated multimedia assets require separate backups.
- A graphical production interface is not yet implemented.

## Development Roadmap

1. Establish a stable bilingual production pipeline.
2. Expand reusable 3D asset libraries.
3. Introduce reusable animation components.
4. Develop JSON-driven scene generation.
5. Automate storyboard-to-scene production.
6. Develop a centralized graphical production interface.

## Repository Policy

This is a private project.

Generated videos, audio files, Blender files, model weights, virtual environments, and temporary render files are excluded from version control.

Source code, episode scripts, configuration files, and documentation are maintained in Git.

External media assets must comply with their respective licenses.

## Development Status

The initial bilingual production pipeline has been implemented and successfully tested with Episode 001.

See PROGRESS.md for development milestones, validation results, known limitations, and planned improvements.

## Author

Ignacio Chañi

Beyond the Byte

The stories behind technology.

All rights reserved.
