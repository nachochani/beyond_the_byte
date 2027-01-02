# Beyond the Byte - Development Progress

Last updated: 2027-01-02

## Current Milestone

Complete and document the first stable bilingual audiovisual production pipeline.

Target version: v1.0.0

Status: Implementation completed. Release preparation in progress.

## Episode 001 - Bluetooth

English title: Why Bluetooth Is Named After a Viking

Spanish topic: The historical origin of the Bluetooth name and symbol.

Production status: Completed in English and Spanish.

Final audiovisual review: Approved.

### Production Results

| Specification | English | Spanish |
|---|---|---|
| Narration duration | 40.640 s | 48.560 s |
| Narration words | 106 | 124 |
| Scenes | 7 | 7 |
| Resolution | 1080 x 1920 | 1080 x 1920 |
| Frame rate | 30 FPS | 30 FPS |
| Preview file size | 5.90 MB | 6.79 MB |
| Full HD file size | 20.12 MB | 23.02 MB |

The original English episode used Kokoro Michael narration and was published before the bilingual pipeline was introduced.

The new bilingual versions have been generated and reviewed. Their publication is a separate pending decision.

## Completed Development Tasks

### Channel and Branding

- [x] Create English YouTube channel.
- [x] Create Spanish YouTube channel.
- [x] Define channel names.
- [x] Create channel logos.
- [x] Create localized banners.
- [x] Define consistent visual identity.
- [x] Define educational short-form content format.
- [x] Establish bilingual production strategy.

### Narration

- [x] Install and configure Kokoro TTS.
- [x] Configure CPU-based PyTorch environment.
- [x] Install Qwen TTS in a separate environment.
- [x] Evaluate Qwen VoiceDesign and Base models.
- [x] Evaluate voice cloning strategies.
- [x] Establish Storyteller and Explorer narrator profiles.
- [x] Create English voice references.
- [x] Create Spanish voice references.
- [x] Implement independent narration engines.
- [x] Implement centralized narration controller.
- [x] Support English, Spanish, and bilingual generation.
- [x] Implement narration configuration metadata.
- [x] Implement SHA-256-based narration change detection.

### Speech Recognition and Synchronization

- [x] Implement Faster Whisper transcription.
- [x] Generate word-level timestamps.
- [x] Configure language-specific recognition models.
- [x] Implement script-to-transcription alignment.
- [x] Implement numerical text normalization.
- [x] Correct transcription spelling differences.
- [x] Remove unmatched transcription hallucinations.
- [x] Repair invalid word durations.
- [x] Implement acoustic silence detection.
- [x] Implement automatic timestamp refinement.
- [x] Generate alignment and refinement reports.
- [x] Preserve manual subtitle correction support.

### 3D Assets

- [x] Create Viking character.
- [x] Create engineer character.
- [x] Create reusable character rig.
- [x] Create retro computer.
- [x] Create smartphone.
- [x] Create laptop.
- [x] Create headphones.
- [x] Create map generator.
- [x] Create technology-inspired environments.
- [x] Create Nordic historical environment.
- [x] Create retro office environment.
- [x] Implement atmospheric particles.
- [x] Implement glow and energy effects.

### Episode 001 Animations

- [x] Bluetooth introduction.
- [x] Harald Bluetooth introduction.
- [x] Scandinavia map.
- [x] Bluetooth naming origin.
- [x] Connected electronic devices.
- [x] Bluetooth rune formation.
- [x] Closing animation.
- [x] Render all seven animations in preview quality.
- [x] Render all seven animations in Full HD.
- [x] Review Full HD animations.

### Rendering and Video Processing

- [x] Implement automated Blender rendering.
- [x] Implement PNG sequence conversion.
- [x] Implement frame recovery and reuse.
- [x] Validate rendered frame dimensions.
- [x] Validate generated video resolution.
- [x] Validate frame count and frame rate.
- [x] Implement shared animation rendering across languages.
- [x] Implement storyboard-based scene synchronization.
- [x] Implement automatic scene duration adjustment.
- [x] Implement language-specific episode assembly.
- [x] Implement preview and Full HD production.
- [x] Implement dynamic ASS subtitles.
- [x] Implement active-word highlighting.
- [x] Integrate refined timestamps into subtitle generation.
- [x] Validate final video properties.

### Audio Production

- [x] Evaluate background music integration.
- [x] Establish ambience-focused audio identity.
- [x] Create procedural sound effects.
- [x] Integrate environmental ambience.
- [x] Implement configurable audio volume.
- [x] Implement configurable audio fades.
- [x] Implement scene-relative audio positioning.
- [x] Implement frame-relative sound effect positioning.
- [x] Implement independent language-specific audio timelines.
- [x] Implement audio clipping protection.
- [x] Review final English audio.
- [x] Review final Spanish audio.

### Production Coordinator

- [x] Implement centralized production execution.
- [x] Implement language selection.
- [x] Implement narration engine selection.
- [x] Implement narrator selection.
- [x] Implement quality selection.
- [x] Implement dependency-based production caching.
- [x] Implement explicit narration reuse.
- [x] Separate production regeneration from forced rendering.
- [x] Implement error handling.
- [x] Implement production timing summaries.
- [x] Validate coordinated bilingual preview production.
- [x] Validate cached production.
- [x] Validate coordinated bilingual Full HD production.
- [x] Complete final audiovisual review.

## Production Architecture

| Module | Responsibility |
|---|---|
| generate_voice.py | Narration engine controller |
| generate_timestamps.py | Speech recognition |
| align_script.py | Script and transcription alignment |
| refine_timestamps.py | Acoustic timestamp refinement |
| generate_subtitles.py | Dynamic subtitle generation |
| generate_timeline.py | Scene synchronization |
| render_animation.py | Blender frame rendering |
| assemble_video.py | Animation clip assembly |
| assemble_episode.py | Language-specific episode assembly |
| mix_ambience.py | Narration, ambience, and sound effect mixing |
| edit_video.py | Final subtitle integration |
| render_episode.py | Central production coordinator |

## Current Narration Configuration

Primary engine: Qwen3-TTS-12Hz-1.7B-Base

Inference device: CPU

Precision: float32

Temperature: 1.0

Seed: 2026

Voice cloning mode: X-vector only

Default narrator: Storyteller

Supported languages:

- English
- Spanish

Alternative engine: Kokoro TTS

The Qwen and Kokoro engines operate in separate Python virtual environments.

## Current Audio Configuration

The production workflow uses contextual ambience and sound effects instead of requiring a continuous background music track.

Episode 001 includes:

- Technology anticipation ambience.
- Nordic winter wind.
- Retro office ambience.
- Computer hum.
- Soft impact sound effect.
- Retro startup sound effect.
- Energy impact sound effect.
- Connection chime.

Audio positioning is defined relative to scene boundaries and animation frames.

This allows audio events to adapt to different narration durations.

External ambience license documentation remains pending.

## Validation Results

### Test 001 - Bilingual Preview Production

Result: Passed.

- Languages completed: 2/2
- Shared scenes processed: 7
- Total execution time: 57 seconds
- Final video files generated successfully.

### Test 002 - Cached Production

Result: Passed.

- Languages completed: 2/2
- Shared scenes processed: 7
- Total execution time: 15 seconds
- Narration preparation and post-production completed in less than one second per language.
- Existing production assets were reused.

Execution time reduction: approximately 73.7%.

### Test 003 - Bilingual Full HD Production

Result: Passed.

- Languages completed: 2/2
- Shared scenes processed: 7
- Total execution time: 81 seconds
- English post-production: approximately 30 seconds
- Spanish post-production: approximately 35 seconds
- Existing Full HD animations reused.

### Test 004 - Final Audiovisual Review

Result: Passed.

Both Full HD videos were reviewed and approved by the project author.

### Test 005 - Selective Regeneration

Result: Passed (manual verification).

- Existing rendered animations were reused.
- Production completed faster than a full regeneration.
- Incremental production behavior was verified.

Detailed per-stage execution logs were not recorded.

## Historical Issues

### Issue 001 - Narration Cut During Audio Mixing

An earlier music-mixing implementation caused part of the narration to be missing.

The previous audio workflow has been replaced by the current ambience and sound effect mixing module.

The issue was not reported during final bilingual video review.

The exact original root cause was not independently confirmed.

### Issue 002 - Transcription Differences

Speech recognition occasionally produced incorrect names, numerical representations, and additional words.

Resolution:

- Implemented script alignment.
- Added numerical normalization.
- Added grouped word matching.
- Added invalid timestamp repair.
- Added alignment reports.

Status: Addressed for Episode 001.

### Issue 003 - Premature Subtitle Timing

Some subtitles appeared before the corresponding spoken words.

Resolution:

- Implemented acoustic silence detection.
- Added conservative timestamp refinement.
- Added sentence-boundary correction rules.
- Integrated refined timestamps into subtitle generation.

Status: Final Episode 001 videos approved.

Further episodes will be used to evaluate generalization.

### Issue 004 - Full HD Rendering Artifacts

Some Full HD animations displayed black square artifacts.

Resolution:

- Adjusted Blender Eevee shadow pool configuration.
- Rendered and reviewed Full HD animation outputs.

Status: Addressed for Episode 001.

## Current Limitations

- Scene creation still requires manual animation development.
- Blender starts once per scene during render validation.
- Most production dependencies use modification-time-based caching.
- Acoustic refinement may require manual review.
- Existing animation text may require language-specific adjustments.
- Voice generation remains computationally expensive on CPU.
- The reusable 3D asset library requires further development.
- Automated storyboard-to-scene generation is not implemented.
- A graphical production interface is not implemented.
- Production behavior has not yet been validated with a second episode.

## Release v1.0.0 Checklist

- [x] Complete bilingual production pipeline.
- [x] Validate preview production.
- [x] Validate cached production.
- [x] Validate Full HD production.
- [x] Approve final audiovisual results.
- [ ] Confirm selective regeneration test.
- [ ] Review dependency requirements.
- [ ] Document both Python environments.
- [ ] Review .gitignore.
- [ ] Review generated files and test directories.
- [ ] Document external audio licenses.
- [ ] Back up voice references and Blender source files.
- [ ] Update project documentation.
- [ ] Commit stable production pipeline.
- [ ] Push changes to GitHub.
- [ ] Create v1.0.0 Git tag.

## Next Development Session

1. Complete release preparation.
2. Review Git repository contents.
3. Verify reproducible environment dependencies.
4. Document external audio assets.
5. Commit and tag the stable production pipeline.
6. Prepare Episode 001 publication metadata.
7. Begin Episode 002.

## Episode 002 - QR Code

Working topic: The story behind the QR code.

Status: Planned.

Development objectives:

- Research the historical origin of the QR code.
- Prepare English and Spanish narration scripts.
- Design a bilingual storyboard.
- Reuse existing technology environments.
- Reuse existing smartphone assets.
- Create reusable QR code and barcode assets.
- Develop additional scenes only where necessary.
- Validate the production pipeline with a new episode.
- Identify reusable animation patterns.

## Long-Term Roadmap

### Phase 1 - Production Foundation

Status: Implemented.

Establish a functional bilingual audiovisual production pipeline.

### Phase 2 - Reusable Asset Library

Status: Next development phase.

Expand libraries of characters, props, environments, materials, animations, ambience, and sound effects.

Extract reusable components during the production of new episodes.

### Phase 3 - Configuration-Driven Animation

Status: Planned.

Develop a reusable scene builder capable of interpreting structured JSON scene configurations.

### Phase 4 - Production Intelligence

Status: Planned.

Reduce manual intervention by converting scripts and storyboards into structured production instructions.

### Phase 5 - Production Interface

Status: Planned.

Develop a centralized graphical interface for managing episodes, narration, rendering, and production settings.

Potential technology stack:

- React
- FastAPI
- Python production modules

### Phase 6 - Content Scalability

Status: Planned.

Build a sustainable production workflow for 30 original stories and 60 localized videos across both channels.

## Development Principles

- Prioritize reusable components.
- Avoid unnecessary paid services.
- Maintain consistent visual and audio identities.
- Automate repetitive tasks.
- Preserve source files and configurations.
- Avoid unnecessary regeneration.
- Keep generated multimedia files outside Git.
- Back up irreplaceable local assets.
- Review final audiovisual quality before publication.
- Improve the production pipeline through real episode development.
- Prioritize content production over unnecessary infrastructure optimization.

## Repository

https://github.com/nachochani/beyond_the_byte

Visibility: Private

Branch: main

Target release: v1.0.0