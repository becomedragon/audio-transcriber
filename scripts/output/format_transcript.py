#!/usr/bin/env python3
"""
格式化转写结果为 Markdown
将合并后的转写结果格式化为易读的 Markdown 文档
"""

import sys
import json
from pathlib import Path
from datetime import datetime


def format_timestamp(seconds):
    """将秒数格式化为 HH:MM:SS"""
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    return f"{hours:02d}:{minutes:02d}:{secs:02d}"


def load_speaker_labels(labels_file):
    """加载说话人标注"""
    if labels_file and Path(labels_file).exists():
        with open(labels_file, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {}


def format_transcript_to_markdown(
    merged_file,
    output_file=None,
    speaker_labels_file=None,
    source_file=None
):
    """
    将转写结果格式化为 Markdown

    Args:
        merged_file: 合并后的 JSON 文件
        output_file: 输出 Markdown 文件
        speaker_labels_file: 说话人标注文件（JSON）
        source_file: 原始音视频文件名
    """
    print(f"正在加载转写结果...")
    data = json.loads(Path(merged_file).read_text(encoding='utf-8'))

    # 加载说话人标注
    speaker_labels = load_speaker_labels(speaker_labels_file)

    # 自动生成输出文件名
    if output_file is None:
        merged_path = Path(merged_file)
        output_file = str(merged_path.parent / f"{merged_path.stem.replace('_merged', '')}_逐字稿.md")

    print(f"正在生成 Markdown 文档...")

    # 构建 Markdown 内容
    lines = []

    # 标题
    lines.append("# 会议记录 / 客户拜访记录\n")

    # 元信息
    lines.append("## 元信息\n")
    lines.append("| 字段 | 内容 |")
    lines.append("|------|------|")

    if source_file:
        lines.append(f"| **原始文件** | {source_file} |")

    duration = data.get("duration", 0)
    hours = int(duration // 3600)
    minutes = int((duration % 3600) // 60)
    secs = int(duration % 60)
    duration_str = f"{hours}小时 {minutes}分 {secs}秒" if hours > 0 else f"{minutes}分 {secs}秒"

    lines.append(f"| **音频时长** | {duration_str} |")
    lines.append(f"| **语言** | {data.get('language', 'unknown').upper()} |")

    # 显示说话人信息
    speakers = data.get("speakers", [])
    if speakers:
        # 应用说话人标注
        labeled_speakers = []
        for speaker in speakers:
            label = speaker_labels.get(speaker, speaker)
            labeled_speakers.append(f"{speaker} ({label})" if speaker != label else speaker)

        lines.append(f"| **参与人** | {', '.join(labeled_speakers)} |\n")

    # 逐字稿
    lines.append("## 逐字稿\n")

    # 按说话人分组
    current_speaker = None
    speaker_segments = []

    for segment in data.get("segments", []):
        speaker = segment["speaker"]
        label = speaker_labels.get(speaker, speaker)

        # 如果说话人改变，输出之前的段落
        if speaker != current_speaker:
            if current_speaker is not None:
                # 输出当前说话人的所有段落
                lines.append(f"### {format_timestamp(speaker_segments[0]['start'])} - {format_timestamp(speaker_segments[-1]['end'])} {current_speaker_label}")
                lines.append("")
                for seg in speaker_segments:
                    lines.append(f"{seg['text']}")
                lines.append("")
                lines.append("---")
                lines.append("")

            current_speaker = speaker
            current_speaker_label = label if label != speaker else f"{speaker}"
            speaker_segments = []

        speaker_segments.append(segment)

    # 输出最后一个说话人的段落
    if current_speaker is not None:
        lines.append(f"### [{format_timestamp(speaker_segments[0]['start'])}] {current_speaker_label}")
        lines.append("")
        for seg in speaker_segments:
            lines.append(f"{seg['text']}")
        lines.append("")

    # 页脚
    lines.append("---")
    lines.append("")
    lines.append(f"*生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*")
    lines.append("")
    lines.append("*由 Audio Transcriber 自动生成*")

    # 写入文件
    content = "\n".join(lines)
    Path(output_file).write_text(content, encoding='utf-8')

    print(f"✓ 已生成逐字稿: {output_file}")

    return output_file


def main():
    if len(sys.argv) < 2:
        print("Usage: format_transcript.py <merged.json> [options]")
        print("\n选项:")
        print("  --output FILE       输出 Markdown 文件")
        print("  --speakers FILE     说话人标注 JSON 文件")
        print("  --source FILE       原始音视频文件名")
        print("\n示例:")
        print("  format_transcript.py meeting_merged.json")
        print("  format_transcript.py meeting_merged.json --output meeting_逐字稿.md")
        print("  format_transcript.py meeting_merged.json --speakers speakers.json --source meeting.mp4")
        sys.exit(1)

    merged_file = sys.argv[1]

    # 解析参数
    output_file = None
    speaker_labels_file = None
    source_file = None

    i = 2
    while i < len(sys.argv):
        if sys.argv[i] == "--output" and i + 1 < len(sys.argv):
            output_file = sys.argv[i + 1]
            i += 2
        elif sys.argv[i] == "--speakers" and i + 1 < len(sys.argv):
            speaker_labels_file = sys.argv[i + 1]
            i += 2
        elif sys.argv[i] == "--source" and i + 1 < len(sys.argv):
            source_file = sys.argv[i + 1]
            i += 2
        else:
            i += 1

    # 检查文件
    if not Path(merged_file).exists():
        print(f"✗ 错误: 文件不存在: {merged_file}")
        sys.exit(1)

    # 格式化
    format_transcript_to_markdown(
        merged_file,
        output_file=output_file,
        speaker_labels_file=speaker_labels_file,
        source_file=source_file
    )


if __name__ == "__main__":
    main()
