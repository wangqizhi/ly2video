# Audio Lyrics Video Generator# Audio Lyrics Video Generator# 音频歌词视频生成器



[中文文档](README.zh-CN.md) | English



Generate videos with synced lyrics from audio files using Python. This tool uses Demucs (vocal separation), Whisper (speech recognition), and FFmpeg (video rendering), with optional AI-powered lyric refinement.[中文文档](README.zh-CN.md) | English使用 Python 将音频与歌词对齐并渲染为带字幕的视频。流程依赖 Demucs（分离人声）、Whisper（语音识别）和 FFmpeg（渲染视频），可选使用 AI 大模型优化歌词。



## Features



- **Demucs** separates vocals to avoid instrumental interferenceGenerate videos with synced lyrics from audio files using Python. This tool uses Demucs (vocal separation), Whisper (speech recognition), and FFmpeg (video rendering), with optional AI-powered lyric refinement.## 功能概览

- **Whisper** automatic speech recognition generates subtitle timelines

- **AI Refinement** (optional): Use Moonshot API to correct recognition results based on original lyrics

- **Video Trimming**: Support `--start` and `--end` parameters to trim audio clips

- **Fade Effects**: Customizable fade-in and fade-out duration for video and audio## Features- **Demucs** 分离人声，避免伴奏干扰识别

- Automatically output ASS subtitles and MP4 videos

- Generate editable timeline files, use `--uply` to re-render videos- **Whisper** 自动语音识别生成字幕时间轴



## Requirements- **Demucs** separates vocals to avoid instrumental interference- **AI 优化**（可选）：使用 Moonshot API 根据原版歌词修正识别结果



- Python 3.8+- **Whisper** automatic speech recognition generates subtitle timelines- **视频裁切**：支持 `--start` 和 `--end` 参数裁剪音频片段

- [uv](https://github.com/astral-sh/uv) (recommended package manager)

- FFmpeg and FFprobe (`ffmpeg -version` and `ffprobe -version` available)- **AI Refinement** (optional): Use Moonshot API to correct recognition results based on original lyrics- **淡入淡出**：可自定义视频和音频的淡入淡出时长

- Whisper (`whisper --help` available)

- Chinese fonts available (recommend Noto Sans CJK or WenQuanYi series)- **Video Trimming**: Support `--start` and `--end` parameters to trim audio clips- 自动输出 ASS 字幕和 MP4 视频



## Installation (using uv)- **Fade Effects**: Customizable fade-in and fade-out duration for video and audio- 生成可编辑的时间轴文件，配合 `--uply` 可重复渲染



```bash- Automatically output ASS subtitles and MP4 videos

# Clone the repository

git clone https://github.com/wangqizhi/ly2video.git- Generate editable timeline files, use `--uply` to re-render videos## 环境要求

cd ly2video



# Create and activate virtual environment

uv venv## Requirements- Python 3.8+

source .venv/bin/activate  # Windows users use .venv\Scripts\activate

- [uv](https://github.com/astral-sh/uv)（推荐的包管理工具）

# Install dependencies

uv pip install -r requirements.txt- Python 3.8+- FFmpeg 和 FFprobe（`ffmpeg -version` 和 `ffprobe -version` 可用）



# Install system dependencies- [uv](https://github.com/astral-sh/uv) (recommended package manager)- Whisper（`whisper --help` 可用）

# FFmpeg: sudo apt install ffmpeg  or  brew install ffmpeg

# Whisper: pip install -U openai-whisper- FFmpeg and FFprobe (`ffmpeg -version` and `ffprobe -version` available)- 可用的中文字体（建议安装 Noto Sans CJK 或文泉驿系列）

```

- Whisper (`whisper --help` available)

## Usage Examples

- Chinese fonts available (recommend Noto Sans CJK or WenQuanYi series)## 安装（基于 uv）

### Basic Usage



```bash

# 1. Auto-recognize audio and generate subtitles & video (no lyrics file needed)## Installation (using uv)```bash

python audio_to_video.py song.mp3

# 克隆代码

# 2. Use original lyrics file, let AI refine recognition results

python audio_to_video.py song.mp3 --lyrics lyrics.txt```bashgit clone <repository-url>



# 3. Use original lyrics, but manually edit timeline (no AI call)# Clone the repositorycd ly2video

python audio_to_video.py song.mp3 --lyrics lyrics.txt --type m

git clone https://github.com/wangqizhi/ly2video.git

# 4. Force re-execute all steps (ignore cache)

python audio_to_video.py song.mp3 --forcecd ly2video# 创建并激活虚拟环境

```

uv venv

### Video Trimming & Effects

# Create and activate virtual environmentsource .venv/bin/activate  # Windows 用户使用 .venv\Scripts\activate

```bash

# 5. Trim audio: from 2min 48sec to enduv venv

python audio_to_video.py song.mp3 --start 00:02:48

source .venv/bin/activate  # Windows users use .venv\Scripts\activate# 安装依赖

# 6. Trim audio: from start to 3min 30sec

python audio_to_video.py song.mp3 --end 00:03:30uv pip install -r requirements.txt



# 7. Trim audio: from 1min 00sec to 2min 30sec# Install dependencies```

python audio_to_video.py song.mp3 --start 00:01:00 --end 00:02:30

uv pip install -r requirements.txt

# 8. Customize fade duration (default 0.5 seconds each)

python audio_to_video.py song.mp3 --start-delay 1.0 --end-delay 2.0## 运行示例



# 9. Customize video size (default 9:16 portrait)# Install system dependencies

python audio_to_video.py song.mp3 --size 16:9

```# FFmpeg: sudo apt install ffmpeg  or  brew install ffmpeg### 基础用法



### Edit Timeline# Whisper: pip install -U openai-whisper



```bash``````bash

# 10. Re-render video after editing timeline file

#     (First run generates song.running/song.timeline)# 1. 自动识别音频生成字幕与视频（无需提供歌词）

vim song.running/song.timeline  # Edit as needed

python audio_to_video.py song.mp3 --uply## Usage Examplespython audio_to_video.py song.mp3



# 11. Edit timeline + trim video

python audio_to_video.py song.mp3 --uply --start 00:02:48

### Basic Usage# 2. 使用原版歌词文件，让 AI 修正识别结果

# 12. View detailed progress logs (optional)

python audio_to_video.py song.mp3 --verbosepython audio_to_video.py song.mp3 --lyrics lyrics.txt

```

```bash

### AI Configuration (Optional)

# 1. Auto-recognize audio and generate subtitles & video (no lyrics file needed)# 3. 使用原版歌词，但手动编辑时间轴（不调用 AI）

If using `--lyrics` without specifying `--type m`, the program will call Moonshot API to optimize lyrics:

python audio_to_video.py song.mp3python audio_to_video.py song.mp3 --lyrics lyrics.txt --type m

- First run will prompt for API Key and save to `.ly2video-config` file

- Subsequent runs automatically read the config file

- Get API Key: [Moonshot AI Platform](https://platform.moonshot.cn/)

# 2. Use original lyrics file, let AI refine recognition results# 4. 强制重新执行全部步骤（忽略缓存）

**Note**: The `.ly2video-config` file contains sensitive information, do not commit to version control.

python audio_to_video.py song.mp3 --lyrics lyrics.txtpython audio_to_video.py song.mp3 --force

After successful execution, you will get in the audio directory:

```

- `song_subtitles.ass` — ASS subtitle file

- `song_YYYYMMDD_HHMMSS_output.mp4` — Rendered video (filename includes generation time)# 3. Use original lyrics, but manually edit timeline (no AI call)

- `song.running/` — Cache directory (contains vocals, recognition results, timeline, etc.)

  - `song.timeline` — Editable timeline filepython audio_to_video.py song.mp3 --lyrics lyrics.txt --type m### 视频裁切与特效

  - `segments.json` — Subtitle data cache

  - `status.json` — Process progress record

  - `demucs/` — Demucs separated vocal files

  - `whisper/` — Whisper recognition raw results# 4. Force re-execute all steps (ignore cache)```bash



## Timeline File Formatpython audio_to_video.py song.mp3 --force# 5. 裁剪音频：从 2分48秒 到结尾



Timeline file located at `<audio_filename>.running/<audio_filename>.timeline`, each line records a subtitle segment:```python audio_to_video.py song.mp3 --start 00:02:48



```

00:12.3 --> 00:16.5 | Example lyric line one

00:18.0 --> 00:21.2 | Example lyric line two### Video Trimming & Effects# 6. 裁剪音频：从开始到 3分30秒

```

python audio_to_video.py song.mp3 --end 00:03:30

- Format: `start --> end | lyric`

- Time format: `MM:SS.S` or `HH:MM:SS````bash

- Supports comments (starting with `#`) and blank lines

- After editing, run `--uply` to re-render the video# 5. Trim audio: from 2min 48sec to end# 7. 裁剪音频：从 1分00秒 到 2分30秒



## Command Line Argumentspython audio_to_video.py song.mp3 --start 00:02:48python audio_to_video.py song.mp3 --start 00:01:00 --end 00:02:30



```

positional arguments:

  audio_file            Audio file path# 6. Trim audio: from start to 3min 30sec# 8. 自定义淡入淡出时长（默认各 0.5 秒）



optional arguments:python audio_to_video.py song.mp3 --end 00:03:30python audio_to_video.py song.mp3 --start-delay 1.0 --end-delay 2.0

  --lyrics, -ly         Original lyrics text file path (optional)

  --type, -t {ai,m}     Lyric processing mode: ai=AI refinement (default), m=manual edit

  --size, -s            Video aspect ratio, default 9:16 (portrait)

  --start               Trim start time, format HH:MM:SS or MM:SS# 7. Trim audio: from 1min 00sec to 2min 30sec# 9. 自定义视频尺寸（默认 9:16 竖屏）

  --end                 Trim end time, format HH:MM:SS or MM:SS

  --start-delay         Fade-in duration (seconds), default 0.5python audio_to_video.py song.mp3 --start 00:01:00 --end 00:02:30python audio_to_video.py song.mp3 --size 16:9

  --end-delay           Fade-out duration (seconds), default 0.5

  --force, -f           Ignore cache and regenerate all data```

  --uply                Use edited timeline file to re-render video

  --verbose, -v         Output detailed processing steps# 8. Customize fade duration (default 0.5 seconds each)

```

python audio_to_video.py song.mp3 --start-delay 1.0 --end-delay 2.0### 编辑时间轴

## Architecture Overview



1. **Demucs**: `python -m demucs --two-stems=vocals` separates vocal track

2. **Whisper**: Automatic speech recognition generates subtitle timestamps and text# 9. Customize video size (default 9:16 portrait)```bash

3. **AI Refinement** (optional): Call Moonshot API to correct recognition results based on original lyrics

4. **ASS Generation**: Write timestamps and lyrics to ASS subtitle filepython audio_to_video.py song.mp3 --size 16:9# 10. 编辑时间轴文件后重新渲染视频

5. **FFmpeg Rendering**:

   - Use `trim` and `atrim` filters to trim video after composition```#     (首次运行会生成 song.running/song.timeline)

   - First overlay subtitles, then trim time segment, finally apply fade effects

   - Ensure subtitle timeline aligns with trimmed audiovim song.running/song.timeline  # 按需编辑



All intermediate products are saved in `<audio_filename>.running/`. By default, only input/output paths are printed. Add `--verbose` to view complete process logs. Use `--force` to clear and regenerate.### Edit Timelinepython audio_to_video.py song.mp3 --uply



## Technical Details



### Video Trimming & Subtitle Alignment```bash# 11. 编辑时间轴 + 裁切视频



The program uses FFmpeg filter chain to ensure subtitles align correctly with trimmed audio:# 10. Re-render video after editing timeline filepython audio_to_video.py song.mp3 --uply --start 00:02:48



1. **Subtitle Overlay**: First overlay complete subtitle file onto video stream#     (First run generates song.running/song.timeline)

2. **Trimming**: Use `trim` and `atrim` in filter chain to trim specified time segment

3. **Reset Timeline**: Use `setpts=PTS-STARTPTS` to reset timelinevim song.running/song.timeline  # Edit as needed# 12. 查看详细进度日志（可选）

4. **Fade Effects**: Apply `fade` and `afade` effects on the reset timeline

python audio_to_video.py song.mp3 --uplypython audio_to_video.py song.mp3 --verbose

This avoids subtitle timing misalignment issues.

```

### Caching Mechanism

# 11. Edit timeline + trim video

- Each step is marked in `status.json` upon completion

- Repeated runs skip completed steps (unless using `--force`)python audio_to_video.py song.mp3 --uply --start 00:02:48### AI 配置（可选）

- `--uply` mode directly reads timeline file, skipping vocal separation and recognition steps



## Security Reminders

# 12. View detailed progress logs (optional)如果使用 `--lyrics` 且不指定 `--type m`，程序会调用 Moonshot API 优化歌词：

Before pushing to GitHub, please ensure:

python audio_to_video.py song.mp3 --verbose

1. ✅ Add `.ly2video-config` to `.gitignore` (contains API Key)

2. ✅ Add `*.running/` to `.gitignore` (cache directory)```- 首次运行会提示输入 API Key，并保存到 `.ly2video-config` 文件

3. ✅ Do not commit test files containing copyrighted music or lyrics

4. ✅ Check code for any hardcoded sensitive information- 后续运行自动读取配置文件



## License### AI Configuration (Optional)- API Key 获取：[Moonshot AI 开放平台](https://platform.moonshot.cn/)



This project is for learning and communication purposes only. When using this tool to process audio and lyrics, please ensure you have the appropriate copyright or authorization.



## ContributingIf using `--lyrics` without specifying `--type m`, the program will call Moonshot API to optimize lyrics:**注意**：`.ly2video-config` 文件包含敏感信息，请勿提交到版本控制系统。



Issues and Pull Requests are welcome!



## Acknowledgments- First run will prompt for API Key and save to `.ly2video-config` file运行成功后将在音频目录得到：



- [Demucs](https://github.com/facebookresearch/demucs) - Music source separation- Subsequent runs automatically read the config file

- [Whisper](https://github.com/openai/whisper) - Automatic speech recognition

- [FFmpeg](https://ffmpeg.org/) - Video processing- Get API Key: [Moonshot AI Platform](https://platform.moonshot.cn/)- `song_subtitles.ass` — ASS 字幕文件

- [Moonshot AI](https://platform.moonshot.cn/) - AI lyric refinement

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
