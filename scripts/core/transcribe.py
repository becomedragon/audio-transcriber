#!/usr/bin/env python3
"""
faster-whisper 转写脚本
使用 faster-whisper 将音频转为文本
"""

import os
import sys
import json
from pathlib import Path


def transcribe(
    audio_file,
    model_size="small",
    language="zh",
    compute_type="int8",
    vad_filter=True,
    output_file=None
):
    """
    转写音频文件

    Args:
        audio_file: 音频文件路径
        model_size: 模型大小 (tiny/base/small/medium/large-v3)
        language: 语言代码 (zh/en/ja/ko/auto)
        compute_type: 计算类型 (int8/float16/float32)
        vad_filter: 是否启用语音活动检测
        output_file: 输出 JSON 文件路径

    Returns:
        转写结果字典
    """
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        print("✗ 错误: 未找到 faster_whisper")
        print("  请安装: pip install faster-whisper")
        sys.exit(1)

    print(f"正在加载模型: {model_size}", flush=True)
    print(f"  计算类型: {compute_type}", flush=True)
    print(f"  语言: {language}", flush=True)

    # 加载模型
    model = WhisperModel(
        model_size,
        device="cpu",
        compute_type=compute_type
    )

    print(f"正在转写: {audio_file}")

    # 转写
    segments, info = model.transcribe(
        audio_file,
        language=language if language != "auto" else None,
        vad_filter=vad_filter,
        word_timestamps=False  # 禁用词级时间戳以提升性能
    )

    print(f"✓ 检测到的语言: {info.language} ({info.language_probability:.2%})")

    # 收集结果
    result = {
        "language": info.language,
        "language_probability": info.language_probability,
        "duration": info.duration,
        "segments": []
    }

    for segment in segments:
        segment_data = {
            "id": segment.id,
            "start": segment.start,
            "end": segment.end,
            "text": segment.text.strip(),
            "words": []
        }

        # 添加词级时间戳（如果有）
        if hasattr(segment, 'words') and segment.words:
            for word in segment.words:
                segment_data["words"].append({
                    "word": word.word,
                    "start": word.start,
                    "end": word.end,
                    "probability": word.probability
                })

        result["segments"].append(segment_data)

        # 显示进度
        print(f"  [{segment.start:.2f}s -> {segment.end:.2f}s] {segment.text.strip()}", flush=True)

    print(f"✓ 转写完成，共 {len(result['segments'])} 个片段", flush=True)

    # 保存到文件
    if output_file:
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(result, f, ensure_ascii=False, indent=2)
        print(f"✓ 已保存到: {output_file}")

    return result


def main():
    if len(sys.argv) < 2:
        print("Usage: transcribe.py <audio_file> [options]")
        print("\n选项:")
        print("  --model SIZE      模型大小 (tiny/base/small/medium/large-v3)，默认: small")
        print("  --lang LANG       语言 (zh/en/ja/ko/auto)，默认: zh")
        print("  --compute TYPE    计算类型 (int8/float16)，默认: int8")
        print("  --output FILE     输出 JSON 文件")
        print("\n示例:")
        print("  transcribe.py meeting.wav")
        print("  transcribe.py meeting.wav --model medium --lang auto")
        print("  transcribe.py meeting.wav --output meeting.json")
        sys.exit(1)

    audio_file = sys.argv[1]

    # 解析参数
    model_size = "small"
    language = "zh"
    compute_type = "int8"
    output_file = None

    i = 2
    while i < len(sys.argv):
        if sys.argv[i] == "--model" and i + 1 < len(sys.argv):
            model_size = sys.argv[i + 1]
            i += 2
        elif sys.argv[i] == "--lang" and i + 1 < len(sys.argv):
            language = sys.argv[i + 1]
            i += 2
        elif sys.argv[i] == "--compute" and i + 1 < len(sys.argv):
            compute_type = sys.argv[i + 1]
            i += 2
        elif sys.argv[i] == "--output" and i + 1 < len(sys.argv):
            output_file = sys.argv[i + 1]
            i += 2
        else:
            i += 1

    # 检查文件
    if not os.path.exists(audio_file):
        print(f"✗ 错误: 文件不存在: {audio_file}")
        sys.exit(1)

    # 自动生成输出文件名
    if output_file is None:
        audio_path = Path(audio_file)
        output_file = str(audio_path.parent / f"{audio_path.stem}_transcription.json")

    # 转写
    transcribe(
        audio_file,
        model_size=model_size,
        language=language,
        compute_type=compute_type,
        output_file=output_file
    )


if __name__ == "__main__":
    main()
