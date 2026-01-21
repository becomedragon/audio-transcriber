#!/usr/bin/env python3
"""
pyannote 说话人识别脚本
使用 pyannote.audio 识别不同说话人
"""

import os
import sys
import json
from pathlib import Path


def diarize(
    audio_file,
    min_speakers=2,
    max_speakers=10,
    output_file=None
):
    """
    说话人识别

    Args:
        audio_file: 音频文件路径
        min_speakers: 最少说话人数量
        max_speakers: 最多说话人数量
        output_file: 输出 JSON 文件路径

    Returns:
        说话人识别结果字典
    """
    try:
        from pyannote.audio import Pipeline
    except ImportError:
        print("✗ 错误: 未找到 pyannote.audio")
        print("  请安装: pip install pyannote.audio")
        print("\n注意: 首次使用需要从 HuggingFace 接受模型使用条款")
        print("  1. 访问: https://huggingface.co/pyannote/speaker-diarization-3.1")
        print("  2. 接受使用条款")
        print("  3. 创建 HuggingFace access token")
        print("  4. 运行: huggingface-cli login")
        sys.exit(1)

    print(f"正在加载说话人识别模型...")
    print(f"  最少说话人: {min_speakers}")
    print(f"  最多说话人: {max_speakers}")

    try:
        # 加载 pipeline
        pipeline = Pipeline.from_pretrained(
            "pyannote/speaker-diarization-3.1",
            token=True  # 使用 token 替代 use_auth_token
        )
    except Exception as e:
        print(f"✗ 加载模型失败: {e}")
        print("\n可能的原因:")
        print("  1. 未登录 HuggingFace")
        print("  2. 未接受模型使用条款")
        print("  3. 网络问题")
        print("\n解决方法:")
        print("  1. 访问 https://huggingface.co/pyannote/speaker-diarization-3.1")
        print("  2. 接受使用条款")
        print("  3. 安装 CLI: pip install huggingface-hub")
        print("  4. 登录: huggingface-cli login")
        sys.exit(1)

    print(f"正在分析: {audio_file}")

    # 移到 CPU（如果有 GPU 可以自动使用）
    import torch
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    pipeline.to(device)

    # 运行 diarization
    try:
        diarization = pipeline(
            audio_file,
            min_speakers=min_speakers,
            max_speakers=max_speakers
        )
    except Exception as e:
        print(f"✗ 说话人识别失败: {e}")
        sys.exit(1)

    # 转换结果为 JSON 格式
    result = {
        "min_speakers": min_speakers,
        "max_speakers": max_speakers,
        "segments": []
    }

    # 获取说话人列表并排序
    speakers = sorted(set(diarization.labels()))

    print(f"✓ 识别到 {len(speakers)} 个说话人: {', '.join(speakers)}")

    for turn, _, speaker in diarization.itertracks(yield_label=True):
        result["segments"].append({
            "start": turn.start,
            "end": turn.end,
            "speaker": speaker
        })
        print(f"  [{turn.start:.2f}s -> {turn.end:.2f}s] {speaker}")

    print(f"✓ 说话人识别完成，共 {len(result['segments'])} 个片段")

    # 保存到文件
    if output_file:
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(result, f, ensure_ascii=False, indent=2)
        print(f"✓ 已保存到: {output_file}")

    return result


def main():
    if len(sys.argv) < 2:
        print("Usage: diarization.py <audio_file> [options]")
        print("\n选项:")
        print("  --min-speakers N  最少说话人数量，默认: 2")
        print("  --max-speakers N  最多说话人数量，默认: 10")
        print("  --output FILE     输出 JSON 文件")
        print("\n示例:")
        print("  diarization.py meeting.wav")
        print("  diarization.py meeting.wav --min-speakers 2 --max-speakers 5")
        print("  diarization.py meeting.wav --output meeting_speakers.json")
        sys.exit(1)

    audio_file = sys.argv[1]

    # 解析参数
    min_speakers = 2
    max_speakers = 10
    output_file = None

    i = 2
    while i < len(sys.argv):
        if sys.argv[i] == "--min-speakers" and i + 1 < len(sys.argv):
            min_speakers = int(sys.argv[i + 1])
            i += 2
        elif sys.argv[i] == "--max-speakers" and i + 1 < len(sys.argv):
            max_speakers = int(sys.argv[i + 1])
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
        output_file = str(audio_path.parent / f"{audio_path.stem}_speakers.json")

    # 说话人识别
    diarize(
        audio_file,
        min_speakers=min_speakers,
        max_speakers=max_speakers,
        output_file=output_file
    )


if __name__ == "__main__":
    main()
