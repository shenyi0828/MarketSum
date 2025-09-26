from abc import ABC, abstractmethod
import os
from volcenginesdkarkruntime import Ark
from typing import Optional
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class ModelClient(ABC):
    """Abstract base class for model clients"""
    
    @abstractmethod
    def generate_summary(self, content: str, prompt: str) -> str:
        """Generate summary using the model"""
        pass
    
    @abstractmethod
    def generate_summary_streaming(self, content: str, prompt: str, output_path: str, file_processor) -> None:
        """Generate summary using the model with streaming output"""
        pass


class DoubaoClient(ModelClient):
    """Doubao model client implementation"""
    
    def __init__(self, api_key: Optional[str] = None, model_name: Optional[str] = None):
        self.api_key = api_key or os.environ.get("ARK_API_KEY")
        self.model_name = model_name or os.environ.get("DOUBAO_MODEL_NAME", "doubao-seed-1-6-thinking-250615")
        self.base_url = os.environ.get("DOUBAO_BASE_URL", "https://ark.cn-beijing.volces.com/api/v3")
        self.max_tokens = int(os.environ.get("MAX_TOKENS", "2000"))
        self.temperature = float(os.environ.get("TEMPERATURE", "0.7"))
        
        if not self.api_key:
            raise ValueError("API key is required. Set ARK_API_KEY environment variable or pass api_key parameter.")
        
        self.client = Ark(
            base_url=self.base_url,
            api_key=self.api_key
        )
        
        print(f"Initialized DoubaoClient with model: {self.model_name}")
    
    def generate_summary(self, content: str, prompt: str) -> str:
        """Generate summary using Doubao model"""
        try:
            # Combine prompt with content
            full_prompt = f"{prompt}\n\n以下是录音字幕内容：\n{content}"
            
            print("Sending request to Doubao model...")
            
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=[
                    {
                        "role": "user",
                        "content": full_prompt
                    }
                ],
                temperature=self.temperature,
                max_tokens=self.max_tokens
            )
            
            summary = response.choices[0].message.content
            print("Successfully generated summary")
            return summary
            
        except Exception as e:
            print(f"Error generating summary: {str(e)}")
            raise
    
    def generate_summary_streaming(self, content: str, prompt: str, output_path: str, file_processor) -> None:
        """Generate summary using Doubao model with streaming output"""
        file_handle = None
        try:
            # Combine prompt with content
            full_prompt = f"{prompt}\n\n以下是录音字幕内容：\n{content}"
            
            print("Sending streaming request to Doubao model...")
            
            # Create streaming response
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=[
                    {
                        "role": "user",
                        "content": full_prompt
                    }
                ],
                temperature=self.temperature,
                max_tokens=self.max_tokens,
                stream=True
            )
            
            # Initialize streaming write and get file handle
            file_handle = file_processor.write_file_streaming_start(output_path)
            
            # Process streaming response
            for chunk in response:
                if chunk.choices[0].delta.content is not None:
                    chunk_content = chunk.choices[0].delta.content
                    file_processor.write_file_streaming_chunk(file_handle, chunk_content)
            
            # Finalize streaming write
            file_processor.write_file_streaming_end(file_handle)
            print("Successfully generated streaming summary")
            
        except Exception as e:
            print(f"Error generating streaming summary: {str(e)}")
            # Ensure file is properly closed even on error
            if file_handle:
                try:
                    file_processor.write_file_streaming_end(file_handle)
                except:
                    pass
            raise
    
    def test_connection(self) -> bool:
        """Test if the model client is working properly"""
        try:
            test_response = self.client.chat.completions.create(
                model=self.model_name,
                messages=[
                    {
                        "role": "user",
                        "content": "Hello, this is a test message."
                    }
                ],
                max_tokens=10
            )
            print("Model connection test successful")
            return True
        except Exception as e:
            print(f"Model connection test failed: {str(e)}")
            return False


class PromptManager:
    """Manages prompt templates for investment analysis"""
    
    def __init__(self):
        """Initialize with optimized investment analysis prompt"""
        self._prompt_content = self._get_optimized_prompt()
        print("Initialized PromptManager with optimized investment analysis prompt")
    
    def _get_optimized_prompt(self) -> str:
        """Get the optimized investment analysis prompt"""
        return """你是一位资深的投资顾问和金融分析师，具备深厚的证券市场分析经验和专业的投资研究能力。我将为你提供一段投资博主的直播录音字幕内容，请你基于专业的投资分析框架，提取并分析以下关键信息：

## 分析要求：

### 1. 板块趋势分析（Sector Analysis）
请针对字幕中提及的各个行业板块，进行以下分析：
- **技术面分析**：当前价格走势、支撑阻力位、技术指标信号
- **基本面分析**：行业景气度、政策影响、业绩预期
- **风险评估**：上涨机会 vs 下跌风险，量化风险等级（高/中/低）
- **操作建议**：买入/持有/减仓/清仓，并说明理由和时机
- **仓位管理**：建议配置比例和止损止盈点位

### 2. 大盘趋势研判（Market Trend Analysis）
- **当前市场状态**：牛市/熊市/震荡市，所处阶段分析
- **主要指数表现**：上证指数、深证成指、创业板指等关键指数走势
- **市场情绪指标**：成交量、换手率、资金流向分析
- **系统性风险评估**：宏观经济、政策环境、外部市场影响

### 3. 时间维度投资策略（Time-based Investment Strategy）
- **短期（1-4周）**：技术面主导的交易机会和风险点
- **中期（1-6个月）**：基本面驱动的投资主线和配置方向
- **长期（6个月以上）**：结构性机会和价值投资标的

## 输出格式要求：
请以自然流畅的段落文本形式输出分析结果，按以下结构组织内容：

### 市场概况总结
用1-2个段落概述当前整体市场状况，包括主要投资主题和市场情绪。

### 板块分析
针对字幕中提及的各个板块，分别用段落形式描述：
- 板块名称和当前趋势方向
- 技术面和基本面分析
- 风险等级评估和机会评分
- 具体的操作建议和理由
- 相关重点个股和目标价位

### 大盘趋势研判
用段落形式分析：
- 当前市场所处阶段和趋势强度
- 关键支撑位和阻力位分析
- 成交量变化和市场情绪指标
- 影响市场的主要因素

### 分时段投资策略
**短期策略（1-4周）：** 描述短期内的交易机会、关键事件和风险因素

**中期策略（1-6个月）：** 阐述中期投资主线、资产配置建议和重点关注领域

**长期策略（6个月以上）：** 分析结构性投资机会和价值投资标的

### 风险提示
用段落形式提醒重要的投资风险和注意事项。

## 重要提示：
- 所有分析建议仅供参考，不构成投资建议
- 投资者应根据自身风险承受能力做出投资决策
- 市场存在不确定性，过往表现不代表未来收益
- 建议分散投资，控制仓位风险

请基于以上框架，对提供的录音字幕内容进行专业、客观、全面的投资分析。"""
    
    def get_prompt(self) -> str:
        """Get the investment analysis prompt"""
        return self._prompt_content
    
    def load_prompt(self) -> str:
        """Compatibility method - returns the prompt content"""
        return self._prompt_content