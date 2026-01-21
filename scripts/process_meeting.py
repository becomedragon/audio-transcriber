#!/usr/bin/env python3
"""
主流程脚本
一键处理音频文件：预处理 → 转写 → 说话人识别 → 格式化 → 生成摘要
"""

import os
import sys
import json
from pathlib import Path


# 添加 scripts 目录到路径
SCRIPT_DIR = Path(__file__).parent
sys.path.insert(0, str(SCRIPT_DIR / "core"))
sys.path.insert(0, str(SCRIPT_DIR / "output"))


def process_audio_file(
    input_file,
    config=None,
    skip_summary=False
):
    """
    完整处理音频文件

    Args:
        input_file: 输入音视频文件
        config: 配置字典
        skip_summary: 是否跳过 AI 摘要生成

    Returns:
        处理结果字典
    """
    # 默认配置
    if config is None:
        config = {
            "transcription": {
                "model_size": "small",
                "language": "zh",
                "compute_type": "int8"
            },
            "diarization": {
                "min_speakers": 2,
                "max_speakers": 10
            },
            "skip_summary": False
        }

    input_path = Path(input_file)
    output_dir = input_path.parent

    print(f"\n{'='*60}")
    print(f"开始处理: {input_file}")
    print(f"{'='*60}\n")

    results = {}

    # ========== 步骤 1: 音频预处理 ==========
    print("【步骤 1/5】音频预处理")
    print("-" * 60)

    try:
        from core.preprocess import convert_audio
        processed_audio = convert_audio(input_file)
        if processed_audio is None:
            print("✗ 音频预处理失败")
            return None
        results["processed_audio"] = processed_audio
    except Exception as e:
        print(f"✗ 音频预处理失败: {e}")
        return None

    # ========== 步骤 2: 语音转文字 ==========
    print(f"\n【步骤 2/5】语音转文字 (faster-whisper {config['transcription']['model_size']})")
    print("-" * 60)

    transcription_file = str(output_dir / f"{input_path.stem}_transcription.json")

    try:
        from core.transcribe import transcribe
        transcribe(
            processed_audio,
            model_size=config["transcription"]["model_size"],
            language=config["transcription"]["language"],
            compute_type=config["transcription"]["compute_type"],
            output_file=transcription_file
        )
        results["transcription"] = transcription_file
    except Exception as e:
        print(f"✗ 转写失败: {e}")
        return None

    # ========== 步骤 3: 说话人识别 ==========
    print(f"\n【步骤 3/5】说话人识别 (pyannote.audio)")
    print("-" * 60)

    speakers_file = str(output_dir / f"{input_path.stem}_speakers.json")

    try:
        from core.diarization import diarize
        diarize(
            processed_audio,
            min_speakers=config["diarization"]["min_speakers"],
            max_speakers=config["diarization"]["max_speakers"],
            output_file=speakers_file
        )
        results["speakers"] = speakers_file
    except Exception as e:
        print(f"✗ 说话人识别失败: {e}")
        print("  将继续处理，但不会有说话人信息")
        results["speakers"] = None

    # ========== 步骤 4: 合并结果 ==========
    print(f"\n【步骤 4/5】合并转写和说话人信息")
    print("-" * 60)

    merged_file = str(output_dir / f"{input_path.stem}_merged.json")

    try:
        if results["speakers"]:
            from core.merge_speakers import merge_transcription_and_speakers
            merge_transcription_and_speakers(
                transcription_file,
                speakers_file,
                merged_file
            )
        else:
            # 没有说话人信息，直接使用转写结果
            import shutil
            shutil.copy(transcription_file, merged_file)
            print("  (无说话人信息，使用转写结果)")
        results["merged"] = merged_file
    except Exception as e:
        print(f"✗ 合并失败: {e}")
        return None

    # ========== 步骤 5: 生成输出 ==========
    print(f"\n【步骤 5/5】生成输出文件")
    print("-" * 60)

    # 5.1 生成逐字稿
    try:
        from output.format_transcript import format_transcript_to_markdown
        transcript_md = format_transcript_to_markdown(
            merged_file,
            source_file=input_path.name
        )
        results["transcript_md"] = transcript_md
        print(f"✓ 逐字稿: {transcript_md}")
    except Exception as e:
        print(f"✗ 逐字稿生成失败: {e}")

    # 5.2 生成会议纪要
    if not skip_summary and os.environ.get("ANTHROPIC_API_KEY"):
        # 询问用户是否生成 AI 摘要
        print("\n" + "=" * 60)
        user_response = input("是否生成 AI 会议纪要？(y/n): ").strip().lower()
        print("=" * 60 + "\n")

        if user_response in ['y', 'yes', '是']:
            try:
                from output.generate_summary import generate_summary
                print("正在生成 AI 会议纪要，请稍候...")
                summary_md = generate_summary(transcript_md)
                results["summary_md"] = summary_md
                print(f"✓ 会议纪要: {summary_md}")
            except Exception as e:
                print(f"✗ 会议纪要生成失败: {e}")
        else:
            print("⊘ 已跳过会议纪要生成")
    elif not skip_summary:
        print("⊘ 跳过会议纪要（未设置 ANTHROPIC_API_KEY）")

    # ========== 完成 ==========
    print(f"\n{'='*60}")
    print(f"✓ 处理完成！")
    print(f"{'='*60}\n")

    print("生成的文件:")
    if "transcript_md" in results:
        print(f"  • {results['transcript_md']}")
    if "summary_md" in results:
        print(f"  • {results['summary_md']}")
    print(f"  • {merged_file} (中间结果)")

    return results


def batch_process(input_dir, config=None, skip_summary=False):
    """
    批量处理目录中的所有音频文件

    Args:
        input_dir: 输入目录
        config: 配置字典
        skip_summary: 是否跳过 AI 摘要
    """
    input_path = Path(input_dir)

    # 支持的音频格式
    audio_extensions = {'.mp3', '.wav', '.m4a', '.flac', '.ogg', '.opus', '.mp4', '.mov', '.avi', '.mkv'}

    # 查找所有音频文件
    audio_files = [
        f for f in input_path.iterdir()
        if f.is_file() and f.suffix.lower() in audio_extensions
        and not f.stem.endswith('_processed')  # 跳过已处理的文件
    ]

    if not audio_files:
        print(f"✗ 未找到音频文件: {input_dir}")
        return

    print(f"找到 {len(audio_files)} 个文件待处理\n")

    results = {}
    for i, audio_file in enumerate(audio_files, 1):
        print(f"\n[{i}/{len(audio_files)}] {audio_file.name}")
        print("=" * 60)

        try:
            result = process_audio_file(str(audio_file), config, skip_summary)
            results[str(audio_file)] = result
        except Exception as e:
            print(f"✗ 处理失败: {e}")
            results[str(audio_file)] = None

    # 汇总
    print(f"\n{'='*60}")
    print(f"批量处理完成")
    print(f"{'='*60}\n")

    success = sum(1 for r in results.values() if r is not None)
    print(f"成功: {success}/{len(audio_files)}")


def main():
    if len(sys.argv) < 2:
        print("Usage: process_meeting.py <input_file|input_dir> [options]")
        print("\n选项:")
        print("  --batch             批量处理目录")
        print("  --model SIZE        模型大小 (tiny/base/small/medium/large-v3)，默认: small")
        print("  --lang LANG         语言 (zh/en/auto)，默认: zh")
        print("  --min-speakers N    最少说话人，默认: 2")
        print("  --max-speakers N    最多说话人，默认: 10")
        print("  --skip-summary      跳过 AI 摘要生成")
        print("\n示例:")
        print("  process_meeting.py meeting.mp3")
        print("  process_meeting.py recordings/ --batch")
        print("  process_meeting.py meeting.mp4 --model medium --lang auto")
        sys.exit(1)

    input_path = sys.argv[1]

    # 解析参数
    config = {
        "transcription": {
            "model_size": "small",
            "language": "zh",
            "compute_type": "int8"
        },
        "diarization": {
            "min_speakers": 2,
            "max_speakers": 10
        }
    }

    batch_mode = False
    skip_summary = False

    i = 2
    while i < len(sys.argv):
        if sys.argv[i] == "--batch":
            batch_mode = True
            i += 1
        elif sys.argv[i] == "--model" and i + 1 < len(sys.argv):
            config["transcription"]["model_size"] = sys.argv[i + 1]
            i += 2
        elif sys.argv[i] == "--lang" and i + 1 < len(sys.argv):
            config["transcription"]["language"] = sys.argv[i + 1]
            i += 2
        elif sys.argv[i] == "--min-speakers" and i + 1 < len(sys.argv):
            config["diarization"]["min_speakers"] = int(sys.argv[i + 1])
            i += 2
        elif sys.argv[i] == "--max-speakers" and i + 1 < len(sys.argv):
            config["diarization"]["max_speakers"] = int(sys.argv[i + 1])
            i += 2
        elif sys.argv[i] == "--skip-summary":
            skip_summary = True
            i += 1
        else:
            i += 1

    # 检查输入
    if not Path(input_path).exists():
        print(f"✗ 错误: 路径不存在: {input_path}")
        sys.exit(1)

    # 处理
    if batch_mode or Path(input_path).is_dir():
        batch_process(input_path, config, skip_summary)
    else:
        process_audio_file(input_path, config, skip_summary)


if __name__ == "__main__":
    main()
