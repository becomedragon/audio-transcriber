# Audio Transcriber 安装指南

## 系统要求

- Python 3.8+
- 至少 8GB 内存
- 5GB 可用磁盘空间
- macOS / Linux / Windows

## 安装步骤

### 1. 安装系统依赖

#### macOS

```bash
# 安装 ffmpeg
brew install ffmpeg

# 验证安装
ffmpeg -version
```

#### Ubuntu / Debian

```bash
# 安装 ffmpeg
sudo apt update
sudo apt install ffmpeg

# 验证安装
ffmpeg -version
```

#### Windows

1. 从 https://ffmpeg.org/download.html 下载 ffmpeg
2. 解压并添加到系统 PATH
3. 验证：`ffmpeg -version`

### 2. 安装 Python 依赖

```bash
# 进入 skill 目录
cd .claude/skills/audio-transcriber

# 创建虚拟环境（推荐）
python3 -m venv venv
source venv/bin/activate  # macOS/Linux
# venv\Scripts\activate  # Windows

# 安装依赖
pip install --upgrade pip
pip install faster-whisper pyannote.audio torch librosa anthropic pyyaml huggingface-hub
```

### 3. 配置 HuggingFace（说话人识别必需）

说话人识别模型需要从 HuggingFace 下载，需要认证：

```bash
# 1. 访问 https://huggingface.co/pyannote/speaker-diarization-3.1
# 2. 阅读并接受使用条款
# 3. 创建 HuggingFace 账号（如果还没有）
# 4. 生成 Access Token: https://huggingface.co/settings/tokens

# 5. 安装 HuggingFace CLI
pip install huggingface-hub

# 6. 登录
huggingface-cli login
# 输入你的 Access Token
```

### 4. 配置 Anthropic API（可选，用于生成会议纪要）

如果需要 AI 自动生成会议纪要：

```bash
# 设置环境变量
export ANTHROPIC_API_KEY="your-api-key-here"

# 或者添加到 ~/.bashrc 或 ~/.zshrc
echo 'export ANTHROPIC_API_KEY="your-api-key-here"' >> ~/.zshrc
source ~/.zshrc
```

### 5. 验证安装

```bash
# 测试 ffmpeg
ffmpeg -version

# 测试 Python 依赖
python -c "import faster_whisper; print('faster-whisper OK')"
python -c "import pyannote.audio; print('pyannote.audio OK')"
python -c "import anthropic; print('anthropic OK')"

# 测试 HuggingFace 认证
huggingface-cli whoami
```

## 模型下载

首次运行时，模型会自动下载：

- **faster-whisper small 模型**：约 250MB
- **pyannote 说话人识别模型**：约 1.5GB

总下载量约 2GB，模型会缓存到本地，无需重复下载。

## 常见问题

### Q1: ffmpeg 未找到

```
✗ 错误: 未找到 ffmpeg
```

**解决**：按照步骤 1 安装 ffmpeg

### Q2: HuggingFace 认证失败

```
✗ 加载模型失败
```

**解决**：
1. 确认已接受模型使用条款：https://huggingface.co/pyannote/speaker-diarization-3.1
2. 重新登录：`huggingface-cli login`
3. 验证：`huggingface-cli whoami`

### Q3: 内存不足

```
RuntimeError: [enforce fail at alloc_cpu.cpp:114]
```

**解决**：
- 使用更小的模型：`--model tiny`
- 关闭其他程序释放内存
- 增加系统交换空间

### Q4: 转写速度慢

**优化建议**：
- 使用 `int8` 量化（默认）
- 使用 GPU（如果有 NVIDIA 显卡）
- 使用更小的模型（tiny 或 base）

## 卸载

```bash
# 删除虚拟环境
rm -rf venv

# 删除模型缓存
rm -rf ~/.cache/huggingface
rm -rf ~/.cache/whisper

# 删除 skill
rm -rf .claude/skills/audio-transcriber
```

## 下一步

安装完成后，查看 [SKILL.md](SKILL.md) 了解使用方法。
