# 音频歌词视频生成器

使用 Python 将现有歌词与音频对齐并渲染为带字幕的视频。流程仅依赖 Demucs（分离人声）、Aeneas（对齐歌词）和 FFmpeg（渲染视频）。

## 功能概览

- Demucs 分离人声，避免伴奏干扰对齐
- Aeneas 基于纯文本歌词生成精确起止时间
- 自动输出 ASS 字幕和 MP4 视频
- 生成可编辑的时间轴文件，配合 `--uply` 可重复渲染

## 环境要求

- Python 3.8+
- [uv](https://github.com/astral-sh/uv)（推荐的包管理工具）
- FFmpeg（`ffmpeg -version` 可用）
- espeak（Aeneas 调用语音合成器，需要 `espeak --version` 可用）
- 可用的中文字体（建议安装 Noto Sans CJK 或文泉驿系列）

## 安装（基于 uv）

```bash
# 克隆代码
git clone <repository-url>
cd ly2video

# 创建并激活虚拟环境
uv venv
source .venv/bin/activate  # Windows 用户使用 .venv\Scripts\activate

# 安装依赖
uv pip install -r requirements.txt
```

## 运行示例

```bash
# 1. 使用歌词文件生成字幕与视频
uv run python audio_to_video.py song.mp3 --lyrics lyrics.txt

# 2. 若需忽略缓存，强制重新执行全部步骤
uv run python audio_to_video.py song.mp3 --lyrics lyrics.txt --force

# 3. 编辑时间轴文件后重新渲染视频
#    (首次运行会生成 song.running/song.timeline)
vim song.running/song.timeline  # 按需编辑
uv run python audio_to_video.py song.mp3 --uply

# 4. 查看详细进度日志（可选）
uv run python audio_to_video.py song.mp3 --lyrics lyrics.txt --verbose
```

运行成功后将在音频目录得到：

- `song_subtitles.ass` — ASS 字幕后缀文件
- `song_YYYYMMDD_HHMMSS_output.mp4` — 渲染完成的视频（文件名包含生成时间）
- `song.running/` — 缓存目录（含人声、对齐结果、时间轴等）

## 时间轴文件格式

时间轴文件位于 `<音频文件名>.running/<音频文件名>.timeline`，每行记录一个字幕片段：

```
00:12.3 --> 00:16.5 | 你好 我的朋友
00:18.0 --> 00:21.2 | 一起走过风雨
```

- `start --> end | lyric`
- 支持注释（以 `#` 开头）和空行
- 编辑完成后运行 `--uply` 重新渲染视频

## 架构概述

1. **Demucs**：`python -m demucs --two-stems=vocals` 分离人声轨道
2. **Aeneas**：根据歌词文本生成片段时间戳（JSON 同步图）
3. **ASS 生成**：将时间戳和歌词写入 ASS 字幕文件
4. **FFmpeg**：`ffmpeg -f lavfi ... -vf ass=...` 叠加字幕并输出 MP4 视频

所有中间产物保存在 `<音频文件名>.running/`，默认运行仅打印输入/输出路径，添加 `--verbose` 可查看完整流程日志。可通过 `--force` 清空并重新生成。