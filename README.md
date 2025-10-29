# Audio Lyrics Video Generator

[中文文档](README.zh-CN.md) | English

Generate videos with synced lyrics from audio files using Python. This tool uses Demucs (vocal separation), Whisper (speech recognition), and FFmpeg (video rendering), with optional AI-powered lyric refinement.

## Features

- **Demucs** separates vocals to avoid instrumental interference
- **Whisper** automatic speech recognition generates subtitle timelines
- **AI Refinement** (optional): Use Moonshot API to correct recognition results based on original lyrics
- **Video Trimming**: Support `--start` and `--end` parameters to trim audio clips
- **Fade Effects**: Customizable fade-in and fade-out duration for video and audio
- **Batch Processing**: Process multiple audio files or entire directories at once
- Automatically output ASS subtitles and MP4 videos
- Generate editable timeline files, use `--uply` to re-render videos

## Requirements

- Python 3.8+
- [uv](https://github.com/astral-sh/uv) (recommended package manager)
- FFmpeg and FFprobe (`ffmpeg -version` and `ffprobe -version` available)
- Whisper (`whisper --help` available)
- Chinese fonts available (recommend Noto Sans CJK or WenQuanYi series)

## Installation (using uv)

```bash
# Clone the repository
git clone https://github.com/wangqizhi/ly2video.git
cd ly2video

# Create and activate virtual environment
uv venv
source .venv/bin/activate  # Windows users use .venv\Scripts\activate

# Install dependencies
uv pip install -r requirements.txt

# Install system dependencies
# FFmpeg: sudo apt install ffmpeg  or  brew install ffmpeg
# Whisper: pip install -U openai-whisper
```

## Usage Examples

### Basic Usage

```bash
# 1. Auto-recognize audio and generate subtitles & video (no lyrics file needed)
python audio_to_video.py song.mp3

# 2. Use original lyrics file, let AI refine recognition results
python audio_to_video.py song.mp3 --lyrics lyrics.txt

# 3. Use original lyrics, but manually edit timeline (no AI call)
python audio_to_video.py song.mp3 --lyrics lyrics.txt --type m

# 4. Force re-execute all steps (ignore cache)
python audio_to_video.py song.mp3 --force
```

### Batch Processing

```bash
# 13. Process all audio files in a directory
python audio_to_video.py /path/to/audio/directory/

# 14. Batch process with shared lyrics file
python audio_to_video.py /path/to/audio/directory/ --lyrics lyrics.txt

# 15. Batch process with custom video parameters
python audio_to_video.py /path/to/audio/directory/ --size 16:9 --start-delay 1.0
```

### Video Trimming & Effects

```bash
# 5. Trim audio: from 2min 48sec to end
python audio_to_video.py song.mp3 --start 00:02:48

# 6. Trim audio: from start to 3min 30sec
python audio_to_video.py song.mp3 --end 00:03:30

# 7. Trim audio: from 1min 00sec to 2min 30sec
python audio_to_video.py song.mp3 --start 00:01:00 --end 00:02:30

# 8. Customize fade duration (default 0.5 seconds each)
python audio_to_video.py song.mp3 --start-delay 1.0 --end-delay 2.0

# 9. Customize video size (default 9:16 portrait)
python audio_to_video.py song.mp3 --size 16:9
```

### Edit Timeline

```bash
# 10. Re-render video after editing timeline file
#     (First run generates song.running/song.timeline)
vim song.running/song.timeline  # Edit as needed
python audio_to_video.py song.mp3 --uply

# 11. Edit timeline + trim video
python audio_to_video.py song.mp3 --uply --start 00:02:48

# 12. View detailed progress logs (optional)
python audio_to_video.py song.mp3 --verbose
```

### AI Configuration (Optional)

If using `--lyrics` without specifying `--type m`, the program will call Moonshot API to optimize lyrics:

- First run will prompt for API Key and save to `.ly2video-config` file
- Subsequent runs automatically read the config file
- Get API Key: [Moonshot AI Platform](https://platform.moonshot.cn/)

**Note**: The `.ly2video-config` file contains sensitive information, do not commit to version control.

After successful execution, you will get in the audio directory:

- `song_subtitles.ass` — ASS subtitle file
- `song_YYYYMMDD_HHMMSS_output.mp4` — Rendered video (filename includes generation time)
- `song.running/` — Cache directory (contains vocals, recognition results, timeline, etc.)
  - `song.timeline` — Editable timeline file
  - `segments.json` — Subtitle data cache
  - `status.json` — Process progress record
  - `demucs/` — Demucs separated vocal files
  - `whisper/` — Whisper recognition raw results

## Timeline File Format

Timeline file located at `<audio_filename>.running/<audio_filename>.timeline`, each line records a subtitle segment:

```
00:12.3 --> 00:16.5 | Example lyric line one
00:18.0 --> 00:21.2 | Example lyric line two
```

- Format: `start --> end | lyric`
- Time format: `MM:SS.S` or `HH:MM:SS`
- Supports comments (starting with `#`) and blank lines
- After editing, run `--uply` to re-render the video

## Command Line Arguments

```
positional arguments:
  audio_file            Audio file path or directory containing audio files

optional arguments:
  --lyrics, -ly         Original lyrics text file path (optional)
  --type, -t {ai,m}     Lyric processing mode: ai=AI refinement (default), m=manual edit
  --size, -s            Video aspect ratio, default 9:16 (portrait)
  --start               Trim start time, format HH:MM:SS or MM:SS
  --end                 Trim end time, format HH:MM:SS or MM:SS
  --start-delay         Fade-in duration (seconds), default 0.5
  --end-delay           Fade-out duration (seconds), default 0.5
  --force, -f           Ignore cache and regenerate all data
  --uply                Use edited timeline file to re-render video
  --verbose, -v         Output detailed processing steps
  --batch, -b           Batch processing mode, automatically enabled when input is a directory
```

## Architecture Overview

1. **Demucs**: `python -m demucs --two-stems=vocals` separates vocal track
2. **Whisper**: Automatic speech recognition generates subtitle timestamps and text
3. **AI Refinement** (optional): Call Moonshot API to correct recognition results based on original lyrics
4. **ASS Generation**: Write timestamps and lyrics to ASS subtitle file
5. **FFmpeg Rendering**:
   - Use `trim` and `atrim` filters to trim video after composition
   - First overlay subtitles, then trim time segment, finally apply fade effects
   - Ensure subtitle timeline aligns with trimmed audio

All intermediate products are saved in `<audio_filename>.running/`. By default, only input/output paths are printed. Add `--verbose` to view complete process logs. Use `--force` to clear and regenerate.

## Technical Details

### Video Trimming & Subtitle Alignment

The program uses FFmpeg filter chain to ensure subtitles align correctly with trimmed audio:

1. **Subtitle Overlay**: First overlay complete subtitle file onto video stream
2. **Trimming**: Use `trim` and `atrim` in filter chain to trim specified time segment
3. **Reset Timeline**: Use `setpts=PTS-STARTPTS` to reset timeline
4. **Fade Effects**: Apply `fade` and `afade` effects on the reset timeline

This avoids subtitle timing misalignment issues.

### Caching Mechanism

- Each step is marked in `status.json` upon completion
- Repeated runs skip completed steps (unless using `--force`)
- `--uply` mode directly reads timeline file, skipping vocal separation and recognition steps

### Batch Processing

- When input is a directory, all supported audio files (mp3, wav, flac, m4a, ogg, aac, wma) are processed
- Each file maintains its own cache directory
- Processing continues even if individual files fail
- Summary report shows success/failure count

## Security Reminders

Before pushing to GitHub, please ensure:

1. ✅ Add `.ly2video-config` to `.gitignore` (contains API Key)
2. ✅ Add `*.running/` to `.gitignore` (cache directory)
3. ✅ Do not commit test files containing copyrighted music or lyrics
4. ✅ Check code for any hardcoded sensitive information

## License

This project is for learning and communication purposes only. When using this tool to process audio and lyrics, please ensure you have the appropriate copyright or authorization.

## Contributing

Issues and Pull Requests are welcome!

## Acknowledgments

- [Demucs](https://github.com/facebookresearch/demucs) - Music source separation
- [Whisper](https://github.com/openai/whisper) - Automatic speech recognition
- [FFmpeg](https://ffmpeg.org/) - Video processing
- [Moonshot AI](https://platform.moonshot.cn/) - AI lyric refinement
