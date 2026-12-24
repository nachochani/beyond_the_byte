
# Beyond the Byte - Development Progress

Last updated: 2026-12-24

## Current Milestone

Complete and publish the first episode while establishing
a reusable audiovisual production pipeline.

## Episode 001

Title: Why Bluetooth Is Named After a Viking

Narration duration: 46.125 seconds

Status: Post-production

## Completed Tasks

### Channel and Branding

- [x] Create YouTube channel
- [x] Define channel name
- [x] Create logo
- [x] Create banner
- [x] Define visual identity
- [x] Define content format

### Narration

- [x] Install Kokoro TTS
- [x] Configure PyTorch CPU environment
- [x] Select Michael voice
- [x] Configure narration speed
- [x] Generate first episode narration
- [x] Generate word-level timestamps

### 3D Assets

- [x] Create Viking character
- [x] Create engineer character
- [x] Create reusable character rig
- [x] Create retro computer
- [x] Create smartphone
- [x] Create laptop
- [x] Create headphones
- [x] Create map generator

### Animations

- [x] Bluetooth introduction
- [x] Harald Bluetooth introduction
- [x] Scandinavia map
- [x] Bluetooth naming origin
- [x] Connected electronic devices
- [x] Bluetooth rune formation
- [x] Closing animation

### Video Processing

- [x] Automated scene rendering
- [x] PNG sequence conversion
- [x] Automated episode assembly
- [x] Narration synchronization
- [x] Dynamic ASS subtitles
- [x] Word highlighting
- [x] Background music integration
- [x] Configurable music volume
- [x] Configurable music fades
- [x] Multiple music preview versions

### Version Control

- [x] Initialize Git repository
- [x] Create .gitignore
- [x] Generate requirements.txt
- [x] Create private GitHub repository
- [x] Push initial project version
- [x] Create project documentation

## Current Audio Configuration

Voice: am_michael
Speed: 0.95
Music gain: 0.03
Music fade in: 0.8 seconds
Music fade out: 1.5 seconds

Music candidates:

- Landing - Godmode
- Traversing - Godmode
- Strange Stuff - Matt Harris
- Long Goodbyes to Longer Friends - Schwartzy

Preferred candidates:

- Landing
- Traversing

The 3% music gain has been approved.

Final track selection is still pending.

## Known Issues

### Issue 001 - Narration Cut During Audio Mixing

Expected narration:

"And it all started with a Viking king."

Observed narration in the music-mixed video:

"Started with a Viking king."

Verification:

- script.txt: Correct
- narration.wav: Correct
- episode_preview.mp4: Correct
- episode_subtitled.mp4: Correct
- Music-mixed output: Issue detected

Proposed fix:

- Use narration.wav directly as the narration source.
- Reset audio timestamps before mixing.
- Temporarily remove the audio limiter.
- Verify the resulting narration.
- Restore clipping protection after testing.

Status: Pending verification.

The exact cause has not yet been confirmed.

## Next Development Session

1. Verify the narration mixing fix.
2. Select the final background music track.
3. Implement procedural sound effect generation.
4. Create a reusable sound effects library.
5. Integrate sound effects into episode.json.
6. Extend edit_video.py to process sound effects.
7. Verify audio synchronization and final audio levels.

## Pending Visual Improvements

- [ ] Improve flat background environments
- [ ] Create reusable technology studio environment
- [ ] Create Nordic historical environment
- [ ] Create retro office environment
- [ ] Improve lighting
- [ ] Add atmospheric particles
- [ ] Add glow and energy effects
- [ ] Improve scene transitions
- [ ] Review subtitle size and placement
- [ ] Render final Full HD animations

## Final Production Checklist

- [ ] Verify narration
- [ ] Select background music
- [ ] Verify external audio licenses
- [ ] Add sound effects
- [ ] Complete visual improvements
- [ ] Render at 1080 x 1920
- [ ] Review final episode
- [ ] Prepare YouTube title and description
- [ ] Publish first YouTube Short

## Long-Term Roadmap

### Phase 1 - First Episode

Complete the first audiovisual production pipeline.

### Phase 2 - Reusable Assets

Expand libraries of characters, props, environments,
animations, music, and sound effects.

### Phase 3 - Production Automation

Reduce manual intervention through centralized episode
configuration and reusable production scripts.

### Phase 4 - Scalability

Develop a unified production system capable of generating
multiple episodes efficiently.

## Development Principles

- Prioritize reusable components.
- Avoid unnecessary paid services.
- Maintain consistent visual and audio identities.
- Automate repetitive tasks.
- Preserve source files and configurations.
- Keep generated multimedia files outside Git.
- Improve the production pipeline with each episode.

## Repository

https://github.com/nachochani/beyond_the_byte

Visibility: Private
Branch: main
