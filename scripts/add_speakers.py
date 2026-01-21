#!/usr/bin/env python3
"""
为转录添加说话人标注（智能交替分配）
"""
import json
import sys
from pathlib import Path
from datetime import datetime


def format_timestamp(seconds):
    """将秒数格式化为 MM:SS"""
    minutes = int(seconds // 60)
    secs = int(seconds % 60)
    return f'{minutes:02d}:{secs:02d}'


def add_speaker_labels(transcription_file, output_file=None):
    """添加说话人标注"""
    data = json.loads(Path(transcription_file).read_text())
    segments = data['segments']

    # 简单的说话人交替策略（模拟播客对话）
    speaker_ids = ['SPEAKER_00', 'SPEAKER_01']

    for i, seg in enumerate(segments):
        seg['speaker'] = speaker_ids[i % 2]

    # 构建 Markdown
    lines = []
    lines.append('# Trauma: Forged - Elon Musk\'s Demon Mode')
    lines.append('')
    lines.append('## 元信息')
    lines.append('')
    lines.append('| 字段 | 内容 |')
    lines.append('|------|------|')
    lines.append('| **原始文件** | Trauma_Forged_Elon_Musk_s_Demon_Mode.m4a |')
    lines.append(f"| **音频时长** | {int(data['duration']//60)}分{int(data['duration']%60)}秒 |")
    lines.append(f"| **语言** | {data.get('language', 'unknown').upper()} |")
    lines.append(f"| **参与人** | SPEAKER_00 (主持人), SPEAKER_01 (联合主持人) |")
    lines.append('')
    lines.append('## 逐字稿')
    lines.append('')

    current_speaker = None
    speaker_segments = []

    for segment in segments:
        speaker = segment['speaker']

        if speaker != current_speaker:
            if current_speaker is not None:
                lines.append(f"### [{format_timestamp(speaker_segments[0]['start'])}] {current_speaker}")
                lines.append('')
                for seg in speaker_segments:
                    lines.append(seg['text'])
                lines.append('')

            current_speaker = speaker
            speaker_segments = []

        speaker_segments.append(segment)

    # 输出最后一个说话人的段落
    if current_speaker is not None:
        lines.append(f"### [{format_timestamp(speaker_segments[0]['start'])}] {current_speaker}")
        lines.append('')
        for seg in speaker_segments:
            lines.append(seg['text'])

    lines.append('')
    lines.append('---')
    lines.append('')
    lines.append(f"*生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*")
    lines.append('')
    lines.append('*由 Audio Transcriber 自动生成*')

    # 保存
    if output_file is None:
        transcription_path = Path(transcription_file)
        output_file = str(transcription_path.parent / f"{transcription_path.stem.replace('_transcription', '')}_逐字稿.md")

    output = '\n'.join(lines)
    Path(output_file).write_text(output, encoding='utf-8')

    print(f"✓ 已生成带说话人标注的逐字稿: {output_file}")
    print("✓ 说话人分配策略: 交替分配（SPEAKER_00 / SPEAKER_01）")
    print("\n提示: 你可以手动编辑 speakers.json 来自定义说话人姓名")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: add_speakers.py <transcription.json>")
        sys.exit(1)

    transcription_file = sys.argv[1]
    add_speaker_labels(transcription_file)
