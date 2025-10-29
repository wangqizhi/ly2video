#!/usr/bin/env python3
"""使用 Demucs + Whisper 生成逐行字幕视频。"""

from __future__ import annotations

import argparse
import json
import math
import shutil
import subprocess
from dataclasses import dataclass
from datetime import datetime
from getpass import getpass
from pathlib import Path
from typing import Dict, List, Optional

import demucs  # type: ignore  # noqa: F401  # 仅用于确保依赖已安装


# 支持的音频文件扩展名
SUPPORTED_AUDIO_EXTENSIONS = {'.mp3', '.wav', '.flac', '.m4a', '.ogg', '.aac', '.wma'}


class PipelineError(RuntimeError):
    """统一的流程错误类型。"""


@dataclass
class Segment:
    text: str
    start: float
    end: float


def ensure_command_available(executable: str) -> None:
    """验证必需的系统命令是否存在。"""

    if shutil.which(executable) is None:
        raise SystemExit(f"未检测到 {executable}，请先安装后再运行。")

    try:
        subprocess.run(
            [executable, "--version"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=False,
        )
    except FileNotFoundError as exc:  # pragma: no cover - 防御性处理
        raise SystemExit(f"未检测到 {executable}，请先安装后再运行。") from exc


def format_timecode(seconds: float) -> str:
    total = max(seconds, 0.0)
    minutes = int(total // 60)
    secs = total - minutes * 60
    return f"{minutes:02d}:{secs:04.1f}"


def parse_timecode(value: str) -> float:
    parts = value.strip().split(":")
    if len(parts) == 2:
        hours = 0
        minutes, seconds = parts
    elif len(parts) == 3:
        hours, minutes, seconds = parts
    else:
        raise PipelineError(f"无法解析时间格式: {value}")

    try:
        total = int(hours) * 3600 + int(minutes) * 60 + float(seconds)
    except ValueError as exc:
        raise PipelineError(f"时间包含非数字字符: {value}") from exc
    return max(total, 0.0)


def to_ass_timestamp(seconds: float) -> str:
    total = max(seconds, 0.0)
    hours = int(total // 3600)
    minutes = int((total % 3600) // 60)
    secs = int(total % 60)
    centiseconds = int(round((total - int(total)) * 100))
    if centiseconds == 100:
        centiseconds = 0
        secs += 1
    if secs == 60:
        secs = 0
        minutes += 1
    if minutes == 60:
        minutes = 0
        hours += 1
    return f"{hours}:{minutes:02d}:{secs:02d}.{centiseconds:02d}"


def detect_font() -> str:
    candidates = [
        "Noto Sans CJK SC",
        "WenQuanYi Zen Hei",
        "Microsoft YaHei",
        "PingFang SC",
        "SimHei",
        "Arial",
    ]

    for name in candidates:
        try:
            result = subprocess.run(
                ["fc-match", name],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                check=False,
            )
        except FileNotFoundError:
            return candidates[0]

        if result.returncode == 0 and result.stdout.strip():
            return name

    return candidates[0]


class ProgressStore:
    def __init__(self, progress_dir: Path) -> None:
        self.progress_dir = progress_dir
        self.status_path = progress_dir / "status.json"
        self.status = self._load_status()

    def _load_status(self) -> Dict[str, Dict[str, object]]:
        if self.status_path.exists():
            with self.status_path.open("r", encoding="utf-8") as fh:
                return json.load(fh)
        return {}

    def save(self) -> None:
        with self.status_path.open("w", encoding="utf-8") as fh:
            json.dump(self.status, fh, ensure_ascii=False, indent=2)

    def mark(self, step: str, **data: object) -> None:
        self.status[step] = {"completed": True, "data": data}
        self.save()

    def is_completed(self, step: str) -> bool:
        return bool(self.status.get(step, {}).get("completed"))

    def get(self, step: str, key: str, default: Optional[object] = None) -> Optional[object]:
        return self.status.get(step, {}).get("data", {}).get(key, default)


class LyricVideoPipeline:
    def __init__(
        self,
        audio_path: Path,
        lyrics_path: Optional[Path],
        lyric_mode: Optional[str],
        size: str,
        start_time: Optional[str],
        end_time: Optional[str],
        start_delay: float,
        end_delay: float,
        force: bool,
        use_timeline: bool,
        verbose: bool,
    ) -> None:
        self.audio_path = audio_path
        self.lyrics_path = lyrics_path
        self.lyric_mode = (lyric_mode or "ai").lower()
        self.size = size
        self.start_time = start_time
        self.end_time = end_time
        self.start_delay = start_delay
        self.end_delay = end_delay
        self.force = force
        self.use_timeline = use_timeline
        self.verbose = verbose

        self.progress_dir = audio_path.parent / f"{audio_path.stem}.running"
        if force and self.progress_dir.exists():
            shutil.rmtree(self.progress_dir)
        self.progress_dir.mkdir(parents=True, exist_ok=True)

        self.store = ProgressStore(self.progress_dir)
        self.segments_path = self.progress_dir / "segments.json"
        self.timeline_path = self.progress_dir / f"{audio_path.stem}.timeline"
        self.config_path = audio_path.parent / ".ly2video-config"

    def log(self, message: str) -> None:
        if self.verbose:
            print(message)

    def run(self) -> None:
        if self.use_timeline:
            segments = self.load_timeline_segments()
        else:
            vocals = self.separate_vocals()
            segments = self.transcribe_with_whisper(vocals)
            segments = self._maybe_refine_with_ai(segments)
            self.write_segments_cache(segments)
            self.write_timeline(segments)

        ass_path = self.render_ass(segments)
        video_path = self.render_video(ass_path)

        print(f"输入音频: {self.audio_path}")
        print(f"输出视频: {video_path}")
        print(f"时间轴文件: {self.timeline_path}")

    def separate_vocals(self) -> Path:
        cached = self.store.get("vocals", "path")
        if not self.force and cached:
            candidate = Path(str(cached))
            if candidate.exists():
                self.log(f"使用缓存人声文件: {candidate}")
                return candidate

        output_root = self.progress_dir / "demucs"
        output_root.mkdir(parents=True, exist_ok=True)

        self.log("正在分离人声 (Demucs)...")
        cmd = [
            "python",
            "-m",
            "demucs",
            "--two-stems=vocals",
            "-o",
            str(output_root),
            str(self.audio_path),
        ]

        try:
            subprocess.run(cmd, check=True)
        except subprocess.CalledProcessError as exc:
            raise PipelineError(f"Demucs 运行失败: {exc}") from exc

        vocals_path = self._locate_vocals(output_root)
        if not vocals_path.exists():
            raise PipelineError("未找到 Demucs 生成的人声文件")

        self.store.mark("vocals", path=str(vocals_path))
        self.log(f"人声文件: {vocals_path}")
        return vocals_path

    def _locate_vocals(self, output_root: Path) -> Path:
        expected = output_root / "htdemucs" / self.audio_path.stem / "vocals.wav"
        if expected.exists():
            return expected

        for candidate in output_root.rglob("vocals.wav"):
            return candidate

        return expected

    def _parse_size(self, size_str: str) -> tuple[int, int]:
        try:
            w_ratio, h_ratio = map(int, size_str.split(':'))
            width = 1280
            height = int(width * h_ratio / w_ratio)
            return width, height
        except ValueError:
            raise PipelineError(f"无效的尺寸格式: {size_str}")

    def _probe_audio_duration(self) -> float:
        candidates = [
            [
                "-select_streams",
                "a:0",
                "-show_entries",
                "stream=duration",
            ],
            [
                "-show_entries",
                "format=duration",
            ],
        ]

        for extra_args in candidates:
            cmd = [
                "ffprobe",
                "-v",
                "error",
                *extra_args,
                "-of",
                "default=noprint_wrappers=1:nokey=1",
                str(self.audio_path),
            ]

            result = subprocess.run(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                check=False,
            )

            if result.returncode != 0:
                continue

            value = result.stdout.strip()
            if not value:
                continue

            try:
                duration = float(value)
            except ValueError:
                continue

            if math.isfinite(duration) and duration > 0.0:
                return duration

        raise PipelineError("无法获取音频时长，请检查音频文件是否损坏")

    def _compute_clip_duration(self) -> float:
        total_duration = self._probe_audio_duration()
        start_seconds = parse_timecode(self.start_time) if self.start_time else 0.0

        if start_seconds >= total_duration:
            raise PipelineError("裁切起始时间超出音频总时长")

        if self.end_time:
            end_seconds = parse_timecode(self.end_time)
            if end_seconds <= start_seconds:
                raise PipelineError("裁切结束时间必须大于起始时间")
            effective_end = min(end_seconds, total_duration)
            clip_duration = effective_end - start_seconds
        else:
            clip_duration = total_duration - start_seconds

        if clip_duration <= 0.0:
            raise PipelineError("裁切后音频时长为 0，请检查开始/结束时间")

        return clip_duration

    def transcribe_with_whisper(self, vocals: Path) -> List[Segment]:
        if not self.force and self.store.is_completed("transcription") and self.segments_path.exists():
            self.log("使用缓存识别结果")
            return self.read_segments_cache()

        self.log("正在使用 Whisper 识别人声...")
        output_dir = self.progress_dir / "whisper"
        output_dir.mkdir(parents=True, exist_ok=True)

        cmd = [
            "whisper",
            str(vocals),
            "--model",
            "medium",
            "--language",
            "zh",
            "--output_dir",
            str(output_dir),
            "--output_format",
            "json",
        ]

        try:
            subprocess.run(cmd, check=True)
        except subprocess.CalledProcessError as exc:
            raise PipelineError(f"Whisper 识别失败: {exc}") from exc

        json_candidates = [
            output_dir / f"{vocals.stem}.json",
            output_dir / f"{vocals.name}.json",
        ]

        json_path: Optional[Path] = None
        for candidate in json_candidates:
            if candidate.exists():
                json_path = candidate
                break

        if not json_path:
            raise PipelineError("未找到 Whisper 输出文件")

        with json_path.open("r", encoding="utf-8") as fh:
            data = json.load(fh)

        segments: List[Segment] = []
        for item in data.get("segments", []):
            text = str(item.get("text", "")).strip()
            if not text:
                continue
            start = float(item.get("start", 0.0))
            end = float(item.get("end", start + 0.5))
            if end <= start:
                end = start + 0.5
            segments.append(Segment(text=text, start=start, end=end))

        if not segments:
            raise PipelineError("Whisper 未产生有效字幕片段")

        self.store.mark("transcription", json_file=str(json_path), count=len(segments))
        self.log(f"Whisper 识别完成，共 {len(segments)} 行")
        return segments

    def _maybe_refine_with_ai(self, segments: List[Segment]) -> List[Segment]:
        if not self.lyrics_path:
            return segments

        if self.lyric_mode == "m":
            self.log("歌词处理模式为手动，请手动调整时间轴文件")
            return segments

        try:
            from openai import OpenAI
        except ImportError as exc:  # pragma: no cover - 确保依赖存在
            raise SystemExit("openai 未安装，请运行 `uv pip install openai`") from exc

        original_text = self.lyrics_path.read_text(encoding="utf-8")
        whisper_timeline = "\n".join(
            f"{format_timecode(seg.start)} --> {format_timecode(seg.end)} | {seg.text}"
            for seg in segments
        )

        if self.config_path.exists():
            with self.config_path.open("r", encoding="utf-8") as f:
                api_key = f.read().strip()
            if not api_key:
                raise PipelineError("配置文件中的 API Key 为空")
        else:
            api_key = getpass("请输入 Moonshot API Key: ")
            if not api_key:
                raise PipelineError("未提供有效的 API Key")
            with self.config_path.open("w", encoding="utf-8") as f:
                f.write(api_key)

        client = OpenAI(api_key=api_key, base_url="https://api.moonshot.cn/v1")
        system_message = {
            "role": "system",
            "content": (
                "你负责修订机器转化的时间轴歌词为正确的时间轴歌词，如果有繁体转化成简体字，"
                "如果一句歌词超过6个字，根据句意用空格分割，切分不超过3份,"
                "仅仅输出时间轴歌词就可以，机器转化歌词为"
                f"{whisper_timeline} , 原版歌词是{original_text}"
            ),
        }
        self.log('prompt:')
        self.log(system_message["content"])
        user_message = {
            "role": "user",
            "content": "请输出修订后的时间轴歌词",
        }

        response = client.chat.completions.create(
            model="kimi-k2-turbo-preview",
            messages=[system_message, user_message],
        )

        try:
            ai_text = response.choices[0].message.content or ""
        except (AttributeError, IndexError) as exc:
            raise PipelineError(f"大模型返回格式异常: {exc}") from exc

        ai_text = ai_text.strip()
        if not ai_text:
            raise PipelineError("大模型未返回任何内容")

        refined_segments = self._parse_timeline_text(ai_text)
        if not refined_segments:
            raise PipelineError("无法从大模型输出解析出有效的时间轴歌词")

        self.lyrics_path.write_text(ai_text, encoding="utf-8")
        self.store.mark("ai_refine", lyric_file=str(self.lyrics_path), count=len(refined_segments))
        self.log("已使用大模型修订歌词并写入原歌词文件")
        return refined_segments

    def _parse_timeline_text(self, content: str) -> List[Segment]:
        segments: List[Segment] = []
        for raw in content.splitlines():
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            if "-->" not in line or "|" not in line:
                continue
            time_part, text_part = line.split("|", 1)
            start_str, end_str = time_part.split("-->")
            start = parse_timecode(start_str.strip())
            end = parse_timecode(end_str.strip())
            if end <= start:
                end = start + 0.5
            text = text_part.strip()
            if not text:
                continue
            segments.append(Segment(text=text, start=start, end=end))
        return segments

    def write_segments_cache(self, segments: List[Segment]) -> None:
        payload = [{"text": seg.text, "start": seg.start, "end": seg.end} for seg in segments]
        with self.segments_path.open("w", encoding="utf-8") as fh:
            json.dump(payload, fh, ensure_ascii=False, indent=2)

    def read_segments_cache(self) -> List[Segment]:
        with self.segments_path.open("r", encoding="utf-8") as fh:
            payload = json.load(fh)
        return [Segment(text=item["text"], start=float(item["start"]), end=float(item["end"])) for item in payload]

    def write_timeline(self, segments: List[Segment]) -> None:
        with self.timeline_path.open("w", encoding="utf-8") as fh:
            fh.write("# start --> end | lyric\n")
            fh.write("# 手动调整字幕后使用 `--uply` 重新生成视频\n\n")
            for seg in segments:
                fh.write(f"{format_timecode(seg.start)} --> {format_timecode(seg.end)} | {seg.text}\n")

        self.log(f"时间轴文件已生成: {self.timeline_path}")

    def load_timeline_segments(self) -> List[Segment]:
        if not self.timeline_path.exists():
            raise PipelineError("找不到时间轴文件，请先运行正常流程生成。")

        self.log(f"从时间轴文件加载歌词: {self.timeline_path}")
        segments: List[Segment] = []
        with self.timeline_path.open("r", encoding="utf-8") as fh:
            for raw in fh:
                line = raw.strip()
                if not line or line.startswith("#"):
                    continue
                if "-->" not in line or "|" not in line:
                    raise PipelineError(f"时间轴格式错误: {line}")
                time_part, text_part = line.split("|", 1)
                start_str, end_str = time_part.split("-->")
                start = parse_timecode(start_str.strip())
                end = parse_timecode(end_str.strip())
                if end <= start:
                    end = start + 0.5
                text = text_part.strip()
                segments.append(Segment(text=text, start=start, end=end))

        if not segments:
            raise PipelineError("时间轴文件中没有有效的字幕行")

        self.write_segments_cache(segments)
        return segments

    def render_ass(self, segments: List[Segment]) -> Path:
        output = self.audio_path.parent / f"{self.audio_path.stem}_subtitles.ass"
        font_name = detect_font()

        header = f"""[Script Info]
Title: {self.audio_path.stem}
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,{font_name},52,&H00FFFFFF,&H000000FF,&H00111111,&H64000000,0,0,0,0,100,100,0,0,1,3,0,5,80,80,60,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""

        with output.open("w", encoding="utf-8") as fh:
            fh.write(header)
            for seg in segments:
                start = to_ass_timestamp(seg.start)
                end = to_ass_timestamp(seg.end)
                fh.write(f"Dialogue: 0,{start},{end},Default,,0,0,0,,{seg.text}\n")

        self.store.mark("subtitles", path=str(output), count=len(segments))
        self.log(f"字幕文件已写入: {output}")
        return output

    def render_video(self, ass_path: Path) -> Path:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output = self.audio_path.parent / f"{self.audio_path.stem}_{timestamp}_output.mp4"
        ass_filter = f"ass={ass_path.as_posix()}"

        width, height = self._parse_size(self.size)
        clip_duration = self._compute_clip_duration()
        start_seconds = parse_timecode(self.start_time) if self.start_time else 0.0
        end_seconds = start_seconds + clip_duration

        fade_in_duration = min(self.start_delay, clip_duration) if self.start_delay > 0 else 0.0
        fade_out_duration = min(self.end_delay, clip_duration) if self.end_delay > 0 else 0.0

        # 构建视频滤镜：字幕叠加 -> 裁切 -> 时间归零 -> 淡入淡出
        video_filters: List[str] = [
            ass_filter,
            f"trim=start={start_seconds:.6f}:end={end_seconds:.6f}",
            "setpts=PTS-STARTPTS",
        ]

        if fade_in_duration > 0:
            video_filters.append(f"fade=t=in:st=0:d={fade_in_duration:.6f}")

        if fade_out_duration > 0 and clip_duration > 0:
            fade_out_start = max(clip_duration - fade_out_duration, 0.0)
            video_filters.append(
                f"fade=t=out:st={fade_out_start:.6f}:d={fade_out_duration:.6f}"
            )

        vf_string = ",".join(video_filters)

        # 构建音频滤镜：裁切 -> 时间归零 -> 淡入淡出
        audio_filters: List[str] = [
            f"atrim=start={start_seconds:.6f}:end={end_seconds:.6f}",
            "asetpts=PTS-STARTPTS",
        ]

        if fade_in_duration > 0:
            audio_filters.append(f"afade=t=in:st=0:d={fade_in_duration:.6f}")

        if fade_out_duration > 0 and clip_duration > 0:
            fade_out_start = max(clip_duration - fade_out_duration, 0.0)
            audio_filters.append(
                f"afade=t=out:st={fade_out_start:.6f}:d={fade_out_duration:.6f}"
            )

        cmd = [
            "ffmpeg",
        ]

        cmd.extend(["-i", str(self.audio_path)])

        # 添加视频流（使用音频时长）
        cmd.extend([
            "-f",
            "lavfi",
            "-i",
            f"color=c=black:s={width}x{height}:rate=30",
        ])

        cmd.extend([
            "-vf",
            vf_string,
            "-map",
            "1:v:0",
            "-map",
            "0:a:0",
        ])

        # 添加音频滤镜
        if audio_filters:
            cmd.extend(["-af", ",".join(audio_filters)])

        cmd.extend([
            "-c:v",
            "libx264",
            "-preset",
            "fast",
            "-crf",
            "20",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-shortest",
            "-movflags",
            "+faststart",
            "-y",
            str(output),
        ])

        self.log("正在使用 FFmpeg 渲染视频...")
        try:
            subprocess.run(cmd, check=True)
        except subprocess.CalledProcessError as exc:
            raise PipelineError(f"FFmpeg 生成视频失败: {exc}") from exc

        self.store.mark("video", path=str(output))
        return output


def collect_audio_files(path: Path) -> List[Path]:
    """收集音频文件。如果是目录，返回目录中所有支持的音频文件；如果是文件，返回单个文件。"""
    if path.is_file():
        if path.suffix.lower() not in SUPPORTED_AUDIO_EXTENSIONS:
            raise SystemExit(f"不支持的音频格式: {path.suffix}")
        return [path]
    elif path.is_dir():
        # Collect all files and filter by extension (case-insensitive)
        audio_files = [
            f for f in path.iterdir()
            if f.is_file() and f.suffix.lower() in SUPPORTED_AUDIO_EXTENSIONS
        ]
        if not audio_files:
            raise SystemExit(f"目录中未找到支持的音频文件: {path}")
        return sorted(audio_files)
    else:
        raise SystemExit(f"路径不存在: {path}")


def process_single_file(
    audio_path: Path,
    lyrics_path: Optional[Path],
    lyric_mode: str,
    size: str,
    start_time: Optional[str],
    end_time: Optional[str],
    start_delay: float,
    end_delay: float,
    force: bool,
    use_timeline: bool,
    verbose: bool,
) -> bool:
    """处理单个音频文件，返回是否成功。"""
    pipeline = LyricVideoPipeline(
        audio_path,
        lyrics_path,
        lyric_mode,
        size,
        start_time,
        end_time,
        start_delay,
        end_delay,
        force,
        use_timeline,
        verbose,
    )
    try:
        pipeline.run()
        return True
    except PipelineError as exc:
        print(f"处理失败 ({audio_path.name}): {exc}")
        return False


def main() -> None:
    parser = argparse.ArgumentParser(description="音频歌词视频生成器 (Demucs + Whisper)")
    parser.add_argument("audio_file", help="音频文件路径或包含音频文件的目录路径")
    parser.add_argument("--lyrics", "-ly", help="原版歌词文本文件路径")
    parser.add_argument("--type", "-t", choices=["ai", "m"], help="歌词处理模式，默认 ai (当提供 --lyrics 时)")
    parser.add_argument("--size", "-s", default="9:16", help="视频宽高比，默认 9:16")
    parser.add_argument("--start", help="裁切起始时间，格式 HH:MM:SS 或 MM:SS")
    parser.add_argument("--end", help="裁切结束时间，格式 HH:MM:SS 或 MM:SS")
    parser.add_argument("--start-delay", type=float, default=0.5, help="淡入时长（秒），默认 0.5")
    parser.add_argument("--end-delay", type=float, default=0.5, help="淡出时长（秒），默认 0.5")
    parser.add_argument("--force", "-f", action="store_true", help="忽略缓存并重新生成全部数据")
    parser.add_argument("--uply", action="store_true", help="使用已编辑的时间轴文件重新渲染视频")
    parser.add_argument("--verbose", "-v", action="store_true", help="输出详细处理步骤")
    parser.add_argument("--batch", "-b", action="store_true", help="批量处理模式，当输入为目录时自动启用")

    args = parser.parse_args()

    input_path = Path(args.audio_file).expanduser().resolve()
    if not input_path.exists():
        raise SystemExit(f"找不到路径: {input_path}")

    # 收集要处理的音频文件
    audio_files = collect_audio_files(input_path)
    is_batch = len(audio_files) > 1 or args.batch

    lyrics_path: Optional[Path] = None
    lyric_mode = args.type or "ai"

    if args.lyrics:
        lyrics_path = Path(args.lyrics).expanduser().resolve()
        if not lyrics_path.exists():
            raise SystemExit(f"找不到歌词文件: {lyrics_path}")
        if is_batch:
            print("警告: 批量处理模式下，所有音频文件将使用相同的歌词文件")
    else:
        if args.type is not None:
            raise SystemExit("--type 仅在提供 --lyrics 时使用")

    ensure_command_available("ffmpeg")
    ensure_command_available("ffprobe")
    ensure_command_available("whisper")

    # 批量处理或单文件处理
    if is_batch:
        print(f"批量处理模式: 共 {len(audio_files)} 个音频文件")
        success_count = 0
        fail_count = 0

        for idx, audio_path in enumerate(audio_files, 1):
            print(f"\n[{idx}/{len(audio_files)}] 处理: {audio_path.name}")
            success = process_single_file(
                audio_path,
                lyrics_path,
                lyric_mode,
                args.size,
                args.start,
                args.end,
                args.start_delay,
                args.end_delay,
                args.force,
                args.uply,
                args.verbose,
            )
            if success:
                success_count += 1
            else:
                fail_count += 1
        
        print(f"\n批量处理完成: 成功 {success_count} 个，失败 {fail_count} 个")
        if fail_count > 0:
            raise SystemExit(1)
    else:
        # 单文件处理
        success = process_single_file(
            audio_files[0],
            lyrics_path,
            lyric_mode,
            args.size,
            args.start,
            args.end,
            args.start_delay,
            args.end_delay,
            args.force,
            args.uply,
            args.verbose,
        )
        if not success:
            raise SystemExit(1)


if __name__ == "__main__":
    main()