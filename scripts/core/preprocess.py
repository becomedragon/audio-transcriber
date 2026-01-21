#!/usr/bin/env python3
"""
音频预处理脚本
使用 ffmpeg 将各种音视频格式转换为标准格式（16kHz 单声道 WAV）
"""

import os
import sys
import subprocess
import json
from pathlib import Path


# 标准音频配置
STANDARD_CONFIG = {
    "sample_rate": 16000,
    "channels": 1,
    "format": "wav",
    "codec": "pcm_s16le"
}


def check_ffmpeg():
    """检查 ffmpeg 是否可用"""
    try:
        subprocess.run(
            ["ffmpeg", "-version"],
            capture_output=True,
            check=True
        )
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        return False


def get_audio_info(file_path):
    """获取音频文件信息"""
    cmd = [
        "ffprobe",
        "-v", "quiet",
        "-print_format", "json",
        "-show_format",
        "-show_streams",
        file_path
    ]

    try:
        result = subprocess.run(cmd, capture_output=True, check=True)
        info = json.loads(result.stdout)

        # 提取音频流信息
        for stream in info.get("streams", []):
            if stream.get("codec_type") == "audio":
                return {
                    "sample_rate": int(stream.get("sample_rate", 0)),
                    "channels": int(stream.get("channels", 0)),
                    "codec": stream.get("codec_name", ""),
                    "duration": float(stream.get("duration", 0))
                }

        return None
    except subprocess.CalledProcessError:
        return None


def is_already_optimal(file_path):
    """检查是否已经是标准格式"""
    info = get_audio_info(file_path)
    if not info:
        return False

    return (
        file_path.endswith('.wav') and
        info["sample_rate"] == STANDARD_CONFIG["sample_rate"] and
        info["channels"] == STANDARD_CONFIG["channels"]
    )


def convert_audio(input_file, output_file=None):
    """
    转换音频到标准格式

    Args:
        input_file: 输入文件路径
        output_file: 输出文件路径（可选，默认自动生成）

    Returns:
        转换后的文件路径，如果不需要转换则返回原文件路径
    """
    # 检查是否需要转换
    if is_already_optimal(input_file):
        print(f"✓ 文件已是标准格式，跳过转换: {input_file}")
        return input_file

    # 生成输出文件名
    if output_file is None:
        input_path = Path(input_file)
        output_file = str(input_path.parent / f"{input_path.stem}_processed.wav")

    # ffmpeg 转换命令
    cmd = [
        "ffmpeg",
        "-i", input_file,           # 输入文件
        "-ar", str(STANDARD_CONFIG["sample_rate"]),  # 采样率
        "-ac", str(STANDARD_CONFIG["channels"]),     # 声道数
        "-acodec", STANDARD_CONFIG["codec"],         # 编码器
        "-y",                        # 覆盖输出文件
        output_file
    ]

    print(f"正在转换音频...")
    print(f"  输入: {input_file}")
    print(f"  输出: {output_file}")

    try:
        subprocess.run(cmd, capture_output=True, check=True)
        print(f"✓ 转换完成")
        return output_file
    except subprocess.CalledProcessError as e:
        print(f"✗ 转换失败: {e}")
        print(f"stderr: {e.stderr.decode()}")
        return None


def main():
    if len(sys.argv) < 2:
        print("Usage: preprocess.py <input_file> [output_file]")
        print("\n示例:")
        print("  preprocess.py meeting.mp3")
        print("  preprocess.py meeting.mp3 meeting_processed.wav")
        sys.exit(1)

    # 检查 ffmpeg
    if not check_ffmpeg():
        print("✗ 错误: 未找到 ffmpeg")
        print("  请安装 ffmpeg: brew install ffmpeg (macOS)")
        sys.exit(1)

    input_file = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else None

    # 检查输入文件
    if not os.path.exists(input_file):
        print(f"✗ 错误: 文件不存在: {input_file}")
        sys.exit(1)

    # 转换音频
    result = convert_audio(input_file, output_file)

    if result:
        print(f"\n输出文件: {result}")
    else:
        sys.exit(1)


if __name__ == "__main__":
    main()
