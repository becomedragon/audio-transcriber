#!/usr/bin/env python3
"""
合并转写和说话人信息
将 faster-whisper 的转写结果与 pyannote 的说话人信息合并
"""

import sys
import json
from pathlib import Path


def load_json(file_path):
    """加载 JSON 文件"""
    with open(file_path, 'r', encoding='utf-8') as f:
        return json.load(f)


def merge_transcription_and_speakers(transcription_file, speakers_file, output_file=None):
    """
    合并转写和说话人信息

    Args:
        transcription_file: 转写结果 JSON 文件
        speakers_file: 说话人识别结果 JSON 文件
        output_file: 输出文件路径

    Returns:
        合并后的结果字典
    """
    print(f"正在加载数据...")
    transcription = load_json(transcription_file)
    speakers = load_json(speakers_file)

    print(f"  转写片段: {len(transcription['segments'])}")
    print(f"  说话人片段: {len(speakers['segments'])}")

    # 为每个转写片段分配说话人
    merged_segments = []

    for trans_seg in transcription["segments"]:
        # 计算片段的中点时间
        midpoint = (trans_seg["start"] + trans_seg["end"]) / 2

        # 找到包含这个时间点的说话人片段
        speaker = None
        for spk_seg in speakers["segments"]:
            if spk_seg["start"] <= midpoint <= spk_seg["end"]:
                speaker = spk_seg["speaker"]
                break

        merged_segment = {
            "start": trans_seg["start"],
            "end": trans_seg["end"],
            "text": trans_seg["text"],
            "speaker": speaker or "UNKNOWN"
        }

        # 添加词级信息（如果有）
        if "words" in trans_seg and trans_seg["words"]:
            merged_segment["words"] = trans_seg["words"]

        merged_segments.append(merged_segment)

    result = {
        "language": transcription.get("language", "unknown"),
        "duration": transcription.get("duration", 0),
        "segments": merged_segments,
        "speakers": sorted(set(seg["speaker"] for seg in merged_segments))
    }

    print(f"✓ 合并完成，共 {len(result['segments'])} 个片段")
    print(f"  说话人: {', '.join(result['speakers'])}")

    # 保存结果
    if output_file:
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(result, f, ensure_ascii=False, indent=2)
        print(f"✓ 已保存到: {output_file}")

    return result


def main():
    if len(sys.argv) < 3:
        print("Usage: merge_speakers.py <transcription.json> <speakers.json> [output.json]")
        print("\n示例:")
        print("  merge_speakers.py meeting_transcription.json meeting_speakers.json")
        print("  merge_speakers.py meeting_transcription.json meeting_speakers.json meeting_merged.json")
        sys.exit(1)

    transcription_file = sys.argv[1]
    speakers_file = sys.argv[2]
    output_file = sys.argv[3] if len(sys.argv) > 3 else None

    # 自动生成输出文件名
    if output_file is None:
        trans_path = Path(transcription_file)
        output_file = str(trans_path.parent / f"{trans_path.stem.replace('_transcription', '')}_merged.json")

    # 检查文件
    if not Path(transcription_file).exists():
        print(f"✗ 错误: 文件不存在: {transcription_file}")
        sys.exit(1)

    if not Path(speakers_file).exists():
        print(f"✗ 错误: 文件不存在: {speakers_file}")
        sys.exit(1)

    # 合并
    merge_transcription_and_speakers(
        transcription_file,
        speakers_file,
        output_file
    )


if __name__ == "__main__":
    main()
