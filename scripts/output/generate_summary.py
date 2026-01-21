#!/usr/bin/env python3
"""
AI 摘要生成脚本
使用 Claude API 根据逐字稿生成会议纪要
"""

import os
import sys
from pathlib import Path


def generate_summary(
    transcript_file,
    output_file=None,
    api_key=None,
    model="claude-sonnet-4-20250514"
):
    """
    使用 Claude API 生成会议纪要

    Args:
        transcript_file: 逐字稿 Markdown 文件或 JSON 文件
        output_file: 输出文件路径
        api_key: Anthropic API Key（如果不提供则从环境变量读取）
        model: 使用的模型
    """
    # 检查 API Key
    if api_key is None:
        api_key = os.environ.get("ANTHROPIC_API_KEY")

    if not api_key:
        print("✗ 错误: 未找到 Anthropic API Key")
        print("  请设置环境变量 ANTHROPIC_API_KEY 或使用 --api-key 参数")
        sys.exit(1)

    try:
        from anthropic import Anthropic
    except ImportError:
        print("✗ 错误: 未找到 anthropic 包")
        print("  请安装: pip install anthropic")
        sys.exit(1)

    # 读取逐字稿
    transcript_path = Path(transcript_file)
    if not transcript_path.exists():
        print(f"✗ 错误: 文件不存在: {transcript_file}")
        sys.exit(1)

    print(f"正在读取逐字稿...")
    if transcript_file.endswith('.json'):
        # 如果是 JSON 文件，读取并简单格式化
        import json
        data = json.loads(transcript_path.read_text(encoding='utf-8'))
        # 将 JSON 转为文本
        transcript_text = "# 逐字稿\n\n"
        for segment in data.get("segments", []):
            transcript_text += f"[{segment['start']:.2f}s] {segment.get('speaker', 'UNKNOWN')}: {segment['text']}\n"
    else:
        # Markdown 文件
        transcript_text = transcript_path.read_text(encoding='utf-8')

    print(f"  逐字稿长度: {len(transcript_text)} 字符")

    # 自动生成输出文件名
    if output_file is None:
        if transcript_file.endswith('.json'):
            output_file = str(transcript_path.parent / f"{transcript_path.stem.replace('_merged', '').replace('_transcription', '')}_纪要.md")
        else:
            output_file = str(transcript_path.parent / f"{transcript_path.stem.replace('_逐字稿', '')}_纪要.md")

    # 构建提示词
    prompt = """你是一个专业的会议记录助手。请根据以下会议逐字稿，生成一份结构化的会议纪要。

要求：
1. 不要在输出中区分说话人（使用"讨论中"、"客户"、"我方"等中性表述）
2. 提取会议的主要内容和关键信息
3. 识别并列出所有待办事项（Action Items），包括负责人和时间节点
4. 提取会议达成的决策和结论
5. 识别下一步行动
6. 保持客观，准确反映讨论内容
7. 使用清晰的章节结构

请生成会议纪要：

---

{transcript}

---

请直接输出 Markdown 格式的会议纪要，不要有其他说明文字。""".format(transcript=transcript_text[:100000])  # 限制长度

    print(f"正在调用 Claude API 生成摘要...")
    print(f"  模型: {model}")

    # 调用 Claude API
    client = Anthropic(api_key=api_key)

    try:
        message = client.messages.create(
            model=model,
            max_tokens=4096,
            temperature=0.3,
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        # 提取回复
        summary = message.content[0].text

    except Exception as e:
        print(f"✗ API 调用失败: {e}")
        sys.exit(1)

    # 添加标题（如果 AI 没有生成）
    if not summary.startswith("#"):
        summary = "# 会议纪要\n\n" + summary

    # 添加页脚
    summary += "\n\n---\n\n"
    summary += f"*生成时间: {Path(__file__).stat().st_mtime}*\n"
    summary += "*由 Audio Transcriber AI 自动生成 - 基于 Claude Sonnet*\n"

    # 保存
    Path(output_file).write_text(summary, encoding='utf-8')
    print(f"✓ 已生成会议纪要: {output_file}")

    return output_file


def main():
    if len(sys.argv) < 2:
        print("Usage: generate_summary.py <transcript.md|transcript.json> [options]")
        print("\n选项:")
        print("  --output FILE       输出 Markdown 文件")
        print("  --api-key KEY      Anthropic API Key（可选，默认从环境变量读取）")
        print("  --model MODEL      Claude 模型，默认: claude-sonnet-4-20250514")
        print("\n示例:")
        print("  generate_summary.py meeting_逐字稿.md")
        print("  generate_summary.py meeting_逐字稿.md --output meeting_纪要.md")
        print("  generate_summary.py meeting_merged.json")
        print("\n注意: 需要设置 ANTHROPIC_API_KEY 环境变量")
        sys.exit(1)

    transcript_file = sys.argv[1]

    # 解析参数
    output_file = None
    api_key = None
    model = "claude-sonnet-4-20250514"

    i = 2
    while i < len(sys.argv):
        if sys.argv[i] == "--output" and i + 1 < len(sys.argv):
            output_file = sys.argv[i + 1]
            i += 2
        elif sys.argv[i] == "--api-key" and i + 1 < len(sys.argv):
            api_key = sys.argv[i + 1]
            i += 2
        elif sys.argv[i] == "--model" and i + 1 < len(sys.argv):
            model = sys.argv[i + 1]
            i += 2
        else:
            i += 1

    # 生成摘要
    generate_summary(
        transcript_file,
        output_file=output_file,
        api_key=api_key,
        model=model
    )


if __name__ == "__main__":
    main()
