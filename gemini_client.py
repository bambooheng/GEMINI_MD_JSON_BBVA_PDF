"""
Gemini API client for structured markdown parsing
"""
import json
import time
import requests
from typing import Dict, Any, Optional
from config import config


class GeminiClient:
    """Client for interacting with Gemini API for markdown parsing"""
    
    def __init__(self):
        """Initialize Gemini API client"""
        config.validate()
        self.api_key = config.gemini_api_key
        self.model_name = config.gemini_model
        self.base_url = "https://api.vectorengine.ai/v1beta/models"
        
        print(f"✓ Initialized Gemini model: {self.model_name}")
    
    def parse_markdown_to_json(self, markdown_content: str, source_file: str) -> Dict[str, Any]:
        """
        Parse markdown content to structured JSON using Gemini
        
        Args:
            markdown_content: The markdown content to parse
            source_file: Original source file name
            
        Returns:
            Dictionary containing structured data
        """
        prompt = self._build_prompt(markdown_content)
        
        print(f"→ Sending markdown to Gemini for analysis...")
        print(f"  Content length: {len(markdown_content)} characters")
        
        try:
            start_time = time.time()
            response_text = self._call_gemini(prompt)
            elapsed = time.time() - start_time
            
            print(f"✓ Received response from Gemini ({elapsed:.2f}s)")
            
            # Extract JSON from response
            result = self._extract_json(response_text)
            
            return result
            
        except Exception as e:
            print(f"✗ Error calling Gemini API: {str(e)}")
            raise
    
    def _call_gemini(self, prompt: str) -> str:
        """
        Call Gemini API using HTTP requests
        
        Args:
            prompt: The prompt to send
            
        Returns:
            Response text from Gemini
        """
        url = f"{self.base_url}/{self.model_name}:generateContent?key={self.api_key}"
        headers = {"Content-Type": "application/json"}
        
        data = {
            "contents": [
                {
                    "role": "user",
                    "parts": [
                        {"text": prompt}
                    ]
                }
            ],
            "generationConfig": {
                "thinking_config": {
                    "include_thoughts": True
                },
                "temperature": config.temperature,
                "maxOutputTokens": config.max_output_tokens
            }
        }
        
        try:
            response = requests.post(url, headers=headers, json=data, timeout=300)
            
            if response.status_code == 200:
                res_json = response.json()
                parts = res_json["candidates"][0]["content"]["parts"]
                
                # Extract text parts from response
                full_response = ""
                for part in parts:
                    if "text" in part:
                        full_response += part["text"]
                    elif "thought" in part:
                        # Optionally log thinking process
                        print(f"  💭 Gemini thinking process detected")
                
                return full_response
            else:
                error_msg = f"{response.status_code} - {response.text}"
                raise Exception(error_msg)
                
        except requests.exceptions.Timeout:
            raise Exception("Request timeout after 300 seconds")
        except requests.exceptions.RequestException as e:
            raise Exception(f"Request failed: {str(e)}")
    
    def _build_prompt(self, markdown_content: str) -> str:
        """
        Build the prompt for Gemini to parse markdown
        
        Args:
            markdown_content: The markdown content
            
        Returns:
            Complete prompt string
        """
        prompt = f"""你是一个专业的文档结构化专家。你的任务是将Markdown文档转换为结构化JSON，确保绝对的零信息丢失。

# 核心原则（必须严格遵守）

## 1. 完整性原则（最高优先级）
**绝对禁止截断、省略、简化任何信息**

- ✅ 提取每一个字符、每一个空格、每一个符号
- ✅ 多行内容必须完整合并为一行
- ✅ 表格的每一个单元格都要完整提取
- ❌ 绝对不能因为内容长就截断
- ❌ 绝对不能省略任何看起来"不重要"的信息
- ❌ 绝对不能只提取"主要"内容而忽略"次要"内容

### 常见错误案例（必须避免）：

❌ **错误1：描述信息截断**
```
原始：SPEI ENVIADO BANAMEX 0906250xx 00002385701804309013 MBAN01002507070069476101 Luis Alberto Corona Huerta
错误提取：SPEI ENVIADO BANAMEX 0906250xx 00002385701804309013 MBAN01002507070069476101
正确提取：SPEI ENVIADO BANAMEX 0906250xx 00002385701804309013 MBAN01002507070069476101 Luis Alberto Corona Huerta
```

❌ **错误2：多行信息未完整合并**
```
原始：
第1行：SPEI RECIBIDOSANTANDER
第2行：5292262PAGO ALMA RUTH CORONA HUERTA
第3行：00014811655024495195
第4行：20250626400140BET0000452922620
第5行：AS INTERMODAL SA DE CV

错误提取：SPEI RECIBIDOSANTANDER 5292262PAGO ALMA RUTH CORONA HUERTA 00014811655024495195
正确提取：SPEI RECIBIDOSANTANDER 5292262PAGO ALMA RUTH CORONA HUERTA 00014811655024495195 20250626400140BET0000452922620 AS INTERMODAL SA DE CV
```

## 2. 通用性原则
**系统必须能处理任意类型的Markdown文档**

- 不要假设文档是银行对账单
- 不要假设有固定的表格结构
- 根据实际内容动态识别结构类型
- 自动适应不同的文档格式

## 3. 字段分离原则
**对于表格数据，正确识别列边界**

当表格中有多列时：
- 识别每列的界限
- 分别提取每列的内容
- "描述"列和"参考号"列是独立的
- 描述列不应包含"Referencia"字样（那属于参考号列）

## 4. 结构化原则
**创建清晰、逻辑的JSON结构**

- 自动识别文档类型（document_type）
- 按内容语义创建合理分区（sections）
- 保持原始层次关系
- 相似内容分组

# JSON输出格式

```json
{{
  "document_type": "根据内容自动识别类型，如：bank_statement, invoice, report, article, contract等",
  "content": {{
    "sections": [
      {{
        "section_type": "根据内容自动识别，如：header, metadata, summary, transactions, table_data等",
        "title": "该分区的标题（可选）",
        "data": {{
          // 该分区的结构化数据
          // 根据内容类型灵活组织
        }}
      }}
    ]
  }}
}}
```

# 表格处理规则

对于表格数据，使用以下结构：

```json
{{
  "section_type": "transactions" // 或 table_data，根据内容判断,
  "data": {{
    "transactions": [  // 或 rows
      {{
        "字段1名称": "完整内容",
        "字段2名称": "完整内容",
        // 重要：每个字段都是该列的完整内容，不能截断
      }}
    ]
  }}
}}
```

# 页面元数据处理

如果文档包含页码、账号等元数据信息，创建专门分区：

```json
{{
  "section_type": "page_metadata",
  "data": {{
    "pages": [
      {{
        "page_number": "X",
        "total_pages": "Y",
        // 其他页面级信息
      }}
    ]
  }}
}}
```

# 验证检查清单

在生成JSON前，必须自查：

1. ☑ 是否有任何描述被截断？（检查每一行）
2. ☑ 是否所有多行内容都已完整合并？
3. ☑ 表格的每个单元格是否完整提取？
4. ☑ 是否有任何数字被遗漏或修改？
5. ☑ 字段分离是否正确（描述vs参考号）？

# 源文档

{markdown_content}

# 输出要求

1. **只返回JSON**，不要任何解释文字
2. **确保JSON格式正确**且可解析
3. **绝对零信息丢失**，完整提取所有内容
4.字段内容必须是该字段的**完整内容**，不能有截断

开始转换：
"""
        return prompt
    
    def _extract_json(self, response_text: str) -> Dict[str, Any]:
        """
        Extract and parse JSON from Gemini response
        
        Args:
            response_text: Raw response from Gemini
            
        Returns:
            Parsed JSON dictionary
        """
        text = response_text.strip()
        
        # Find JSON code block if present
        json_start = text.find('```json')
        if json_start != -1:
            # Extract content after ```json
            json_content = text[json_start + 7:]
            # Find the closing ```
            json_end = json_content.find('```')
            if json_end != -1:
                text = json_content[:json_end].strip()
            else:
                text = json_content.strip()
        elif text.find('```') != -1:
            # Generic code block
            first_block = text.find('```')
            json_content = text[first_block + 3:]
            json_end = json_content.find('```')
            if json_end != -1:
                text = json_content[:json_end].strip()
        
        # Try to find JSON object by looking for first {
        brace_start = text.find('{')
        if brace_start != -1:
            # Find matching closing brace
            brace_count = 0
            for i in range(brace_start, len(text)):
                if text[i] == '{':
                    brace_count += 1
                elif text[i] == '}':
                    brace_count -= 1
                    if brace_count == 0:
                        text = text[brace_start:i+1]
                        break
        
        text = text.strip()
        
        try:
            # Parse JSON
            result = json.loads(text)
            print(f"✓ Successfully parsed JSON response")
            return result
        except json.JSONDecodeError as e:
            print(f"✗ Failed to parse JSON: {str(e)}")
            print(f"Response text (first 1000 chars):\n{response_text[:1000]}")
            raise ValueError(f"Invalid JSON response from Gemini: {str(e)}")
    
    def test_connection(self) -> bool:
        """
        Test the connection to Gemini API
        
        Returns:
            True if connection successful
        """
        try:
            response = self._call_gemini("Hello, this is a test.")
            return True
        except Exception as e:
            print(f"✗ Connection test failed: {str(e)}")
            return False

