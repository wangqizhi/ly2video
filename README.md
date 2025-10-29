# Audio Lyrics Video Generator# 音频歌词视频生成器



[中文文档](README.zh-CN.md) | English使用 Python 将音频与歌词对齐并渲染为带字幕的视频。流程依赖 Demucs（分离人声）、Whisper（语音识别）和 FFmpeg（渲染视频），可选使用 AI 大模型优化歌词。



Generate videos with synced lyrics from audio files using Python. This tool uses Demucs (vocal separation), Whisper (speech recognition), and FFmpeg (video rendering), with optional AI-powered lyric refinement.## 功能概览



## Features- **Demucs** 分离人声，避免伴奏干扰识别

- **Whisper** 自动语音识别生成字幕时间轴

- **Demucs** separates vocals to avoid instrumental interference- **AI 优化**（可选）：使用 Moonshot API 根据原版歌词修正识别结果

- **Whisper** automatic speech recognition generates subtitle timelines- **视频裁切**：支持 `--start` 和 `--end` 参数裁剪音频片段

- **AI Refinement** (optional): Use Moonshot API to correct recognition results based on original lyrics- **淡入淡出**：可自定义视频和音频的淡入淡出时长

- **Video Trimming**: Support `--start` and `--end` parameters to trim audio clips- 自动输出 ASS 字幕和 MP4 视频

- **Fade Effects**: Customizable fade-in and fade-out duration for video and audio- 生成可编辑的时间轴文件，配合 `--uply` 可重复渲染

- Automatically output ASS subtitles and MP4 videos

- Generate editable timeline files, use `--uply` to re-render videos## 环境要求



## Requirements- Python 3.8+

- [uv](https://github.com/astral-sh/uv)（推荐的包管理工具）

- Python 3.8+- FFmpeg 和 FFprobe（`ffmpeg -version` 和 `ffprobe -version` 可用）

- [uv](https://github.com/astral-sh/uv) (recommended package manager)- Whisper（`whisper --help` 可用）

- FFmpeg and FFprobe (`ffmpeg -version` and `ffprobe -version` available)- 可用的中文字体（建议安装 Noto Sans CJK 或文泉驿系列）

- Whisper (`whisper --help` available)

- Chinese fonts available (recommend Noto Sans CJK or WenQuanYi series)## 安装（基于 uv）



## Installation (using uv)```bash

# 克隆代码

```bashgit clone <repository-url>

# Clone the repositorycd ly2video

git clone https://github.com/wangqizhi/ly2video.git

cd ly2video# 创建并激活虚拟环境

uv venv

# Create and activate virtual environmentsource .venv/bin/activate  # Windows 用户使用 .venv\Scripts\activate

uv venv

source .venv/bin/activate  # Windows users use .venv\Scripts\activate# 安装依赖

uv pip install -r requirements.txt

# Install dependencies```

uv pip install -r requirements.txt

## 运行示例

# Install system dependencies

# FFmpeg: sudo apt install ffmpeg  or  brew install ffmpeg### 基础用法

# Whisper: pip install -U openai-whisper

``````bash

# 1. 自动识别音频生成字幕与视频（无需提供歌词）

## Usage Examplespython audio_to_video.py song.mp3



### Basic Usage# 2. 使用原版歌词文件，让 AI 修正识别结果

python audio_to_video.py song.mp3 --lyrics lyrics.txt

```bash

# 1. Auto-recognize audio and generate subtitles & video (no lyrics file needed)# 3. 使用原版歌词，但手动编辑时间轴（不调用 AI）

python audio_to_video.py song.mp3python audio_to_video.py song.mp3 --lyrics lyrics.txt --type m



# 2. Use original lyrics file, let AI refine recognition results# 4. 强制重新执行全部步骤（忽略缓存）

python audio_to_video.py song.mp3 --lyrics lyrics.txtpython audio_to_video.py song.mp3 --force

```

# 3. Use original lyrics, but manually edit timeline (no AI call)

python audio_to_video.py song.mp3 --lyrics lyrics.txt --type m### 视频裁切与特效



# 4. Force re-execute all steps (ignore cache)```bash

python audio_to_video.py song.mp3 --force# 5. 裁剪音频：从 2分48秒 到结尾

```python audio_to_video.py song.mp3 --start 00:02:48



### Video Trimming & Effects# 6. 裁剪音频：从开始到 3分30秒

python audio_to_video.py song.mp3 --end 00:03:30

```bash

# 5. Trim audio: from 2min 48sec to end# 7. 裁剪音频：从 1分00秒 到 2分30秒

python audio_to_video.py song.mp3 --start 00:02:48python audio_to_video.py song.mp3 --start 00:01:00 --end 00:02:30



# 6. Trim audio: from start to 3min 30sec# 8. 自定义淡入淡出时长（默认各 0.5 秒）

python audio_to_video.py song.mp3 --end 00:03:30python audio_to_video.py song.mp3 --start-delay 1.0 --end-delay 2.0



# 7. Trim audio: from 1min 00sec to 2min 30sec# 9. 自定义视频尺寸（默认 9:16 竖屏）

python audio_to_video.py song.mp3 --start 00:01:00 --end 00:02:30python audio_to_video.py song.mp3 --size 16:9

```

# 8. Customize fade duration (default 0.5 seconds each)

python audio_to_video.py song.mp3 --start-delay 1.0 --end-delay 2.0### 编辑时间轴



# 9. Customize video size (default 9:16 portrait)```bash

python audio_to_video.py song.mp3 --size 16:9# 10. 编辑时间轴文件后重新渲染视频

```#     (首次运行会生成 song.running/song.timeline)

vim song.running/song.timeline  # 按需编辑

### Edit Timelinepython audio_to_video.py song.mp3 --uply



```bash# 11. 编辑时间轴 + 裁切视频

# 10. Re-render video after editing timeline filepython audio_to_video.py song.mp3 --uply --start 00:02:48

#     (First run generates song.running/song.timeline)

vim song.running/song.timeline  # Edit as needed# 12. 查看详细进度日志（可选）

python audio_to_video.py song.mp3 --uplypython audio_to_video.py song.mp3 --verbose

```

# 11. Edit timeline + trim video

python audio_to_video.py song.mp3 --uply --start 00:02:48### AI 配置（可选）



# 12. View detailed progress logs (optional)如果使用 `--lyrics` 且不指定 `--type m`，程序会调用 Moonshot API 优化歌词：

python audio_to_video.py song.mp3 --verbose

```- 首次运行会提示输入 API Key，并保存到 `.ly2video-config` 文件

- 后续运行自动读取配置文件

### AI Configuration (Optional)- API Key 获取：[Moonshot AI 开放平台](https://platform.moonshot.cn/)



If using `--lyrics` without specifying `--type m`, the program will call Moonshot API to optimize lyrics:**注意**：`.ly2video-config` 文件包含敏感信息，请勿提交到版本控制系统。



- First run will prompt for API Key and save to `.ly2video-config` file运行成功后将在音频目录得到：

- Subsequent runs automatically read the config file

- Get API Key: [Moonshot AI Platform](https://platform.moonshot.cn/)- `song_subtitles.ass` — ASS 字幕文件

- `song_YYYYMMDD_HHMMSS_output.mp4` — 渲染完成的视频（文件名包含生成时间）

**Note**: The `.ly2video-config` file contains sensitive information, do not commit to version control.- `song.running/` — 缓存目录（含人声、识别结果、时间轴等）

  - `song.timeline` — 可编辑的时间轴文件

After successful execution, you will get in the audio directory:  - `segments.json` — 字幕数据缓存

  - `status.json` — 流程进度记录

- `song_subtitles.ass` — ASS subtitle file  - `demucs/` — Demucs 分离的人声文件

- `song_YYYYMMDD_HHMMSS_output.mp4` — Rendered video (filename includes generation time)  - `whisper/` — Whisper 识别的原始结果

- `song.running/` — Cache directory (contains vocals, recognition results, timeline, etc.)

  - `song.timeline` — Editable timeline file## 时间轴文件格式

  - `segments.json` — Subtitle data cache

  - `status.json` — Process progress record时间轴文件位于 `<音频文件名>.running/<音频文件名>.timeline`，每行记录一个字幕片段：

  - `demucs/` — Demucs separated vocal files

  - `whisper/` — Whisper recognition raw results```

00:12.3 --> 00:16.5 | 示例歌词第一句

## Timeline File Format00:18.0 --> 00:21.2 | 示例歌词第二句

```

Timeline file located at `<audio_filename>.running/<audio_filename>.timeline`, each line records a subtitle segment:

- 格式：`start --> end | lyric`

```- 时间格式：`MM:SS.S` 或 `HH:MM:SS`

00:12.3 --> 00:16.5 | Example lyric line one- 支持注释（以 `#` 开头）和空行

00:18.0 --> 00:21.2 | Example lyric line two- 编辑完成后运行 `--uply` 重新渲染视频

```

## 命令行参数

- Format: `start --> end | lyric`

- Time format: `MM:SS.S` or `HH:MM:SS````

- Supports comments (starting with `#`) and blank linespositional arguments:

- After editing, run `--uply` to re-render the video  audio_file            音频文件路径



## Command Line Argumentsoptional arguments:

  --lyrics, -ly         原版歌词文本文件路径（可选）

```  --type, -t {ai,m}     歌词处理模式：ai=AI修正（默认），m=手动编辑

positional arguments:  --size, -s            视频宽高比，默认 9:16（竖屏）

  audio_file            Audio file path  --start               裁切起始时间，格式 HH:MM:SS 或 MM:SS

  --end                 裁切结束时间，格式 HH:MM:SS 或 MM:SS

optional arguments:  --start-delay         淡入时长（秒），默认 0.5

  --lyrics, -ly         Original lyrics text file path (optional)  --end-delay           淡出时长（秒），默认 0.5

  --type, -t {ai,m}     Lyric processing mode: ai=AI refinement (default), m=manual edit  --force, -f           忽略缓存并重新生成全部数据

  --size, -s            Video aspect ratio, default 9:16 (portrait)  --uply                使用已编辑的时间轴文件重新渲染视频

  --start               Trim start time, format HH:MM:SS or MM:SS  --verbose, -v         输出详细处理步骤

  --end                 Trim end time, format HH:MM:SS or MM:SS```

  --start-delay         Fade-in duration (seconds), default 0.5

  --end-delay           Fade-out duration (seconds), default 0.5## 架构概述

  --force, -f           Ignore cache and regenerate all data

  --uply                Use edited timeline file to re-render video1. **Demucs**：`python -m demucs --two-stems=vocals` 分离人声轨道

  --verbose, -v         Output detailed processing steps2. **Whisper**：自动语音识别生成字幕时间戳和文本

```3. **AI 优化**（可选）：调用 Moonshot API 根据原版歌词修正识别结果

4. **ASS 生成**：将时间戳和歌词写入 ASS 字幕文件

## Architecture Overview5. **FFmpeg 渲染**：

   - 使用 `trim` 和 `atrim` 滤镜在合成后裁切视频

1. **Demucs**: `python -m demucs --two-stems=vocals` separates vocal track   - 先叠加字幕，再裁切时间段，最后应用淡入淡出

2. **Whisper**: Automatic speech recognition generates subtitle timestamps and text   - 确保字幕时间轴与裁切后的音频对齐

3. **AI Refinement** (optional): Call Moonshot API to correct recognition results based on original lyrics

4. **ASS Generation**: Write timestamps and lyrics to ASS subtitle file所有中间产物保存在 `<音频文件名>.running/`，默认运行仅打印输入/输出路径，添加 `--verbose` 可查看完整流程日志。可通过 `--force` 清空并重新生成。

5. **FFmpeg Rendering**:

   - Use `trim` and `atrim` filters to trim video after composition## 技术细节

   - First overlay subtitles, then trim time segment, finally apply fade effects

   - Ensure subtitle timeline aligns with trimmed audio### 视频裁切与字幕对齐



All intermediate products are saved in `<audio_filename>.running/`. By default, only input/output paths are printed. Add `--verbose` to view complete process logs. Use `--force` to clear and regenerate.程序使用 FFmpeg 滤镜链确保字幕与裁切后的音频正确对齐：



## Technical Details1. **字幕叠加**：先将完整字幕文件叠加到视频流

2. **裁切**：使用 `trim` 和 `atrim` 在滤镜链中裁切指定时间段

### Video Trimming & Subtitle Alignment3. **时间归零**：用 `setpts=PTS-STARTPTS` 重置时间轴

4. **淡入淡出**：在归零后的时间轴上应用 `fade` 和 `afade` 效果

The program uses FFmpeg filter chain to ensure subtitles align correctly with trimmed audio:

这样可以避免字幕时间错位的问题。

1. **Subtitle Overlay**: First overlay complete subtitle file onto video stream

2. **Trimming**: Use `trim` and `atrim` in filter chain to trim specified time segment### 缓存机制

3. **Reset Timeline**: Use `setpts=PTS-STARTPTS` to reset timeline

4. **Fade Effects**: Apply `fade` and `afade` effects on the reset timeline- 每个步骤完成后会在 `status.json` 中标记

- 重复运行时会跳过已完成的步骤（除非使用 `--force`）

This avoids subtitle timing misalignment issues.- `--uply` 模式直接读取时间轴文件，跳过人声分离和识别步骤



### Caching Mechanism## 安全提醒



- Each step is marked in `status.json` upon completion在推送到 GitHub 前，请确保：

- Repeated runs skip completed steps (unless using `--force`)

- `--uply` mode directly reads timeline file, skipping vocal separation and recognition steps1. ✅ 将 `.ly2video-config` 添加到 `.gitignore`（包含 API Key）

2. ✅ 将 `*.running/` 添加到 `.gitignore`（缓存目录）

## Security Reminders3. ✅ 不要提交包含版权音乐或歌词的测试文件

4. ✅ 检查代码中是否有硬编码的敏感信息

Before pushing to GitHub, please ensure:

## 许可协议

1. ✅ Add `.ly2video-config` to `.gitignore` (contains API Key)

2. ✅ Add `*.running/` to `.gitignore` (cache directory)本项目仅供学习交流使用。使用本工具处理音频和歌词时，请确保拥有相应的版权或授权。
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
