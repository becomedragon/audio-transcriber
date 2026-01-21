---
name: audio-transcriber
description: 本地音频转写工具，完全本地化处理音视频文件，支持 99 种语言，自动识别说话人，生成逐字稿和 AI 会议纪要。适用于客户拜访记录、会议记录、访谈转录等场景。支持 MP3/WAV/M4A/MP4/MOV 等常见格式，处理 1 小时音频约需 20 分钟。当用户需要转写录音、生成会议纪要、处理客户访谈记录时使用此 skill。
license: MIT
---

# Audio Transcriber

完全本地化的音频转写工具，将音视频文件转换为结构化的会议记录。

## 核心功能

- **完全本地化**：音频处理和转写完全在本地进行，保护隐私
- **说话人识别**：自动区分不同发言人（SPEAKER_00, SPEAKER_01...）
- **双输出格式**：
  - 逐字稿：完整对话文本 + 说话人标签 + 时间戳
  - 会议纪要：AI 生成的摘要（可选，需 API Key）
- **多语言支持**：99 种语言（zh/en/ja/ko/auto）
- **批量处理**：支持整个文件夹

## 快速开始

### 1. 安装依赖

```bash
# Python
pip install faster-whisper pyannote.audio torch librosa anthropic pyyaml huggingface-hub

# 系统
brew install ffmpeg  # macOS
```

### 2. 配置（可选）

```bash
# 说话人识别需要 HuggingFace 认证
huggingface-cli login

# AI 摘要需要 API Key
export ANTHROPIC_API_KEY="your-key"
```

### 3. 使用

```bash
# 处理单个文件
python scripts/process_meeting.py meeting.mp3

# 批量处理
python scripts/process_meeting.py recordings/ --batch

# 跳过 AI 摘要
python scripts/process_meeting.py meeting.mp3 --skip-summary

# 指定语言和模型
python scripts/process_meeting.py meeting.mp3 --lang en --model small
```

### 4. 输出文件

- `meeting_逐字稿.md`：完整逐字稿（说话人 + 时间戳）
- `meeting_纪要.md`：AI 会议纪要（如果生成）
- `meeting_merged.json`：中间结果

## 说话人标注

编辑 `config/speakers.json`：

```json
{
  "SPEAKER_00": "张总",
  "SPEAKER_01": "李经理"
}
```

重新生成：

```bash
python scripts/output/format_transcript.py meeting_merged.json --speakers config/speakers.json
```

## 配置优化

编辑 `config/config.yaml`：

```yaml
transcription:
  model_size: "tiny"  # tiny(最快)/base/small/medium/large-v3(最准)
  compute_type: "int8"  # int8(快)/float16(准)
  language: "zh"

diarization:
  min_speakers: 2
  max_speakers: 10
```

## 性能参考（1 小时音频）

| 模型 | 转写时间 |
|------|---------|
| tiny | ~5 分钟 |
| small | ~12 分钟 |
| medium | ~20 分钟 |

## 分步处理（高级）

```bash
# 1. 预处理 → 2. 转写 → 3. 说话人识别 → 4. 合并 → 5. 生成逐字稿
python scripts/core/preprocess.py meeting.mp3
python scripts/core/transcribe.py meeting_processed.wav
python scripts/core/diarization.py meeting_processed.wav
python scripts/core/merge_speakers.py meeting_transcription.json meeting_speakers.json
python scripts/output/format_transcript.py meeting_merged.json
```

## 常见问题

**Q: ffmpeg 未找到**
```bash
brew install ffmpeg  # macOS
sudo apt install ffmpeg  # Ubuntu
```

**Q: HuggingFace 认证失败**
1. 访问 https://huggingface.co/pyannote/speaker-diarization-3.1
2. 接受使用条款
3. 运行 `huggingface-cli login`

**Q: 无需说话人识别**
使用 `scripts/add_speakers.py` 自动交替标注 SPEAKER_00/SPEAKER_01

## 支持格式

音频：MP3, WAV, FLAC, OGG, M4A, OPUS
视频：MP4, MOV, AVI, MKV, WebM

完整语言列表：https://github.com/openai/whisper/blob/main/whisper/tokenizer.py
