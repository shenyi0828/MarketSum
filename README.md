# MarketSum - 投资录音字幕智能总结工具

一个基于豆包大模型的投资录音字幕智能分析工具，能够批量处理录音字幕文件并生成专业的投资分析报告。支持Bilibili字幕下载。

## 快速开始

### 1. 环境设置（Conda + environment.yml）

```bash
# 使用 Conda 一次性创建环境（包含 Python 3.11 与所有依赖）
conda env create -f environment.yml

# 激活环境
conda activate marketsum

# 如依赖有更新，可执行：
conda env update -f environment.yml
```

### 2. 配置环境变量

在项目根目录创建并编辑 `.env` 文件：

```bash
ARK_API_KEY=your_doubao_api_key_here
DOUBAO_MODEL_NAME=doubao-seed-1-6-thinking-250615
DOUBAO_BASE_URL=https://ark.cn-beijing.volces.com/api/v3
MAX_TOKENS=2000
TEMPERATURE=0.7

# B站字幕下载（可选）
BILIBILI_SESSDATA=your_sessdata_value
BILIBILI_BILI_JCT=your_bili_jct_value
BILIBILI_BUVID3=your_buvid3_value

# UP主ID配置（可选，不设置则手动输入）
UP_MASTER_ID=123456789                    # 单个UP主ID（用于download_up_history.py）
UP_MASTER_IDS=123456,789012,345678        # 多个UP主ID，逗号分隔（用于download_yesterday_videos.py）

# 路径（可选）
SRT_DIR=srt
OUTPUT_DIR=output
```

### 3. 使用方法

#### 批量处理字幕文件（在已激活的 Conda 环境中）
```bash
# 处理 srt/ 目录下各UP主的字幕文件
python src/batch_processor.py
# 结果保存在 output/summary/<mid>/ 目录
```

#### B站字幕下载（在已激活的 Conda 环境中）
```bash
# 下载指定UP主的历史视频字幕
python src/download_up_history.py

# 下载昨天的视频字幕
python src/download_yesterday_videos.py
```

## 功能特性

- **智能总结**: 基于豆包大模型的专业投资内容分析
- **批量处理**: 自动处理多个录音字幕文件
- **B站字幕下载**: 支持批量下载B站UP主视频字幕
- **多格式支持**: 支持 .txt、.srt、.vtt 等字幕格式
- **模块化设计**: 采用策略模式和外观模式，易于扩展

## 项目结构

```
MarketSum/
├── src/                    # 核心源代码
│   ├── bilibili_downloader.py      # Bilibili字幕下载器
│   ├── file_processor.py           # 文件处理器
│   ├── model_client.py             # 大模型客户端
│   ├── batch_processor.py          # 批量处理器
│   ├── download_up_history.py      # UP主历史视频下载
│   └── download_yesterday_videos.py # 昨日视频下载
├── srt/                    # 下载的字幕文件（按UP主ID分组）
├── output/                 # 处理结果输出
│   └── summary/            # 智能总结结果（按UP主ID分组）
└── requirements.txt        # 项目依赖
```

## B站凭据获取

1. 在浏览器中登录 bilibili.com
2. 打开开发者工具（F12）
3. 在 Application/Storage > Cookies 中找到：
   - `SESSDATA`
   - `bili_jct`
   - `buvid3`
4. 复制这些值到 `.env` 文件

## 输出内容

生成的摘要包含：
- **市场概况总结**: 整体市场状况和主要投资主题
- **板块分析**: 各行业板块的技术面、基本面分析和操作建议
- **大盘趋势研判**: 市场阶段、支撑阻力位、成交量分析
- **投资策略**: 短期、中期、长期的投资建议
- **风险提示**: 重要的投资风险和注意事项

**文件映射规则**: `srt/<mid>/filename.srt` → `output/summary/<mid>/filename.txt`

## 故障排除

### 常见问题与解决

1. **API Key 配置问题**
   - 确保 `.env` 文件中的 `ARK_API_KEY` 已正确设置

2. **依赖安装/更新问题**
   - 推荐使用 environment.yml 更新：
     ```bash
     conda env update -f environment.yml
     ```
   - 或在已激活环境内使用 pip：
     ```bash
     pip install --upgrade -r requirements.txt
     ```

3. **Conda 环境问题（重置环境）**
   ```bash
   conda remove -n marketsum --all
   conda env create -f environment.yml
   ```

## 许可证

本项目仅供学习和研究使用。