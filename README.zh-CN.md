# 音频歌词视频生成器

中文文档 | [English](README.md)

使用 Python 将音频与歌词对齐并渲染为带字幕的视频。流程依赖 Demucs（分离人声）、Whisper（语音识别）和 FFmpeg（渲染视频），可选使用 AI 大模型优化歌词。

## 功能概览

- **Demucs** 分离人声，避免伴奏干扰识别
- **Whisper** 自动语音识别生成字幕时间轴
- **AI 优化**（可选）：使用 Moonshot API 根据原版歌词修正识别结果
- **视频裁切**：支持 `--start` 和 `--end` 参数裁剪音频片段
- **淡入淡出**：可自定义视频和音频的淡入淡出时长
- **批量处理**：支持一次处理多个音频文件或整个目录
- 自动输出 ASS 字幕和 MP4 视频
- 生成可编辑的时间轴文件，配合 `--uply` 可重复渲染

## 环境要求

- Python 3.8+
- [uv](https://github.com/astral-sh/uv)（推荐的包管理工具）
- FFmpeg 和 FFprobe（`ffmpeg -version` 和 `ffprobe -version` 可用）
- Whisper（`whisper --help` 可用）
- 可用的中文字体（建议安装 Noto Sans CJK 或文泉驿系列）

## 安装（基于 uv）

```bash
# 克隆代码
git clone https://github.com/wangqizhi/ly2video.git
cd ly2video

# 创建并激活虚拟环境
uv venv
source .venv/bin/activate  # Windows 用户使用 .venv\Scripts\activate

# 安装依赖
uv pip install -r requirements.txt

# 安装系统依赖
# FFmpeg: sudo apt install ffmpeg  或  brew install ffmpeg
# Whisper: pip install -U openai-whisper
```

## 运行示例

### 基础用法

```bash
# 1. 自动识别音频生成字幕与视频（无需提供歌词）
python audio_to_video.py song.mp3

# 2. 使用原版歌词文件，让 AI 修正识别结果
python audio_to_video.py song.mp3 --lyrics lyrics.txt

# 3. 使用原版歌词，但手动编辑时间轴（不调用 AI）
python audio_to_video.py song.mp3 --lyrics lyrics.txt --type m

# 4. 强制重新执行全部步骤（忽略缓存）
python audio_to_video.py song.mp3 --force
```

### 批量处理

```bash
# 13. 批量处理目录中的所有音频文件
python audio_to_video.py /path/to/audio/directory/

# 14. 批量处理目录中的所有音频文件，使用相同的歌词文件
python audio_to_video.py /path/to/audio/directory/ --lyrics lyrics.txt

# 15. 批量处理并自定义视频参数
python audio_to_video.py /path/to/audio/directory/ --size 16:9 --start-delay 1.0
```

### 视频裁切与特效

```bash
# 5. 裁剪音频：从 2分48秒 到结尾
python audio_to_video.py song.mp3 --start 00:02:48

# 6. 裁剪音频：从开始到 3分30秒
python audio_to_video.py song.mp3 --end 00:03:30

# 7. 裁剪音频：从 1分00秒 到 2分30秒
python audio_to_video.py song.mp3 --start 00:01:00 --end 00:02:30

# 8. 自定义淡入淡出时长（默认各 0.5 秒）
python audio_to_video.py song.mp3 --start-delay 1.0 --end-delay 2.0

# 9. 自定义视频尺寸（默认 9:16 竖屏）
python audio_to_video.py song.mp3 --size 16:9
```

### 编辑时间轴

```bash
# 10. 编辑时间轴文件后重新渲染视频
#     (首次运行会生成 song.running/song.timeline)
vim song.running/song.timeline  # 按需编辑
python audio_to_video.py song.mp3 --uply

# 11. 编辑时间轴 + 裁切视频
python audio_to_video.py song.mp3 --uply --start 00:02:48

# 12. 查看详细进度日志（可选）
python audio_to_video.py song.mp3 --verbose
```

### AI 配置（可选）

如果使用 `--lyrics` 且不指定 `--type m`，程序会调用 Moonshot API 优化歌词：

- 首次运行会提示输入 API Key，并保存到 `.ly2video-config` 文件
- 后续运行自动读取配置文件
- API Key 获取：[Moonshot AI 开放平台](https://platform.moonshot.cn/)

**注意**：`.ly2video-config` 文件包含敏感信息，请勿提交到版本控制系统。

运行成功后将在音频目录得到：

- `song_subtitles.ass` — ASS 字幕文件
- `song_YYYYMMDD_HHMMSS_output.mp4` — 渲染完成的视频（文件名包含生成时间）
- `song.running/` — 缓存目录（含人声、识别结果、时间轴等）
  - `song.timeline` — 可编辑的时间轴文件
  - `segments.json` — 字幕数据缓存
  - `status.json` — 流程进度记录
  - `demucs/` — Demucs 分离的人声文件
  - `whisper/` — Whisper 识别的原始结果

## 时间轴文件格式

时间轴文件位于 `<音频文件名>.running/<音频文件名>.timeline`，每行记录一个字幕片段：

```
00:12.3 --> 00:16.5 | 示例歌词第一句
00:18.0 --> 00:21.2 | 示例歌词第二句
```

- 格式：`start --> end | lyric`
- 时间格式：`MM:SS.S` 或 `HH:MM:SS`
- 支持注释（以 `#` 开头）和空行
- 编辑完成后运行 `--uply` 重新渲染视频

## 命令行参数

```
positional arguments:
  audio_file            音频文件路径或包含音频文件的目录路径

optional arguments:
  --lyrics, -ly         原版歌词文本文件路径（可选）
  --type, -t {ai,m}     歌词处理模式：ai=AI修正（默认），m=手动编辑
  --size, -s            视频宽高比，默认 9:16（竖屏）
  --start               裁切起始时间，格式 HH:MM:SS 或 MM:SS
  --end                 裁切结束时间，格式 HH:MM:SS 或 MM:SS
  --start-delay         淡入时长（秒），默认 0.5
  --end-delay           淡出时长（秒），默认 0.5
  --force, -f           忽略缓存并重新生成全部数据
  --uply                使用已编辑的时间轴文件重新渲染视频
  --verbose, -v         输出详细处理步骤
  --batch, -b           批量处理模式，当输入为目录时自动启用
```

## 架构概述

1. **Demucs**：`python -m demucs --two-stems=vocals` 分离人声轨道
2. **Whisper**：自动语音识别生成字幕时间戳和文本
3. **AI 优化**（可选）：调用 Moonshot API 根据原版歌词修正识别结果
4. **ASS 生成**：将时间戳和歌词写入 ASS 字幕文件
5. **FFmpeg 渲染**：
   - 使用 `trim` 和 `atrim` 滤镜在合成后裁切视频
   - 先叠加字幕，再裁切时间段，最后应用淡入淡出
   - 确保字幕时间轴与裁切后的音频对齐

所有中间产物保存在 `<音频文件名>.running/`，默认运行仅打印输入/输出路径，添加 `--verbose` 可查看完整流程日志。可通过 `--force` 清空并重新生成。

## 技术细节

### 视频裁切与字幕对齐

程序使用 FFmpeg 滤镜链确保字幕与裁切后的音频正确对齐：

1. **字幕叠加**：先将完整字幕文件叠加到视频流
2. **裁切**：使用 `trim` 和 `atrim` 在滤镜链中裁切指定时间段
3. **时间归零**：用 `setpts=PTS-STARTPTS` 重置时间轴
4. **淡入淡出**：在归零后的时间轴上应用 `fade` 和 `afade` 效果

这样可以避免字幕时间错位的问题。

### 缓存机制

- 每个步骤完成后会在 `status.json` 中标记
- 重复运行时会跳过已完成的步骤（除非使用 `--force`）
- `--uply` 模式直接读取时间轴文件，跳过人声分离和识别步骤

## 安全提醒

在推送到 GitHub 前，请确保：

1. ✅ 将 `.ly2video-config` 添加到 `.gitignore`（包含 API Key）
2. ✅ 将 `*.running/` 添加到 `.gitignore`（缓存目录）
3. ✅ 不要提交包含版权音乐或歌词的测试文件
4. ✅ 检查代码中是否有硬编码的敏感信息

## 许可协议

本项目仅供学习交流使用。使用本工具处理音频和歌词时，请确保拥有相应的版权或授权。