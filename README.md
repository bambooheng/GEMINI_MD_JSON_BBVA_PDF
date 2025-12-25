# Markdown转JSON转换器

使用Gemini API将任意Markdown文件智能转换为结构化JSON，确保零信息丢失和清晰的层次结构。

## 功能特点

- ✅ **零信息丢失** - 提取所有数据，包括文本、表格、数字、日期等
- ✅ **智能结构化** - 自动识别文档类型并创建语义化分区
- ✅ **通用性强** - 支持任意Markdown文件，不限于特定格式
- ✅ **保持原样** - 保留原始语言、数值精度、日期格式
- ✅ **清晰层次** - 生成层次清晰的JSON结构

## 安装

### 1. 克隆或下载项目

```bash
cd d:\GEMINI_MD_JSON_BBVA_PDF
```

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

### 3. 配置API密钥

复制 `.env.example` 为 `.env` 并设置您的Gemini API密钥：

```bash
copy .env.example .env
```

编辑 `.env` 文件：

```
GEMINI_API_KEY=your_actual_api_key_here
```

## 使用方法

### 基本用法

```bash
python md_to_json.py -i input.md -o output.json
```

### 包含原始Markdown文本

```bash
python md_to_json.py -i input.md -o output.json --include-raw
```

### 测试API连接

```bash
python md_to_json.py --test
```

### 命令行参数

- `-i, --input`: 输入Markdown文件路径（必需）
- `-o, --output`: 输出JSON文件路径（必需）
- `--include-raw`: 在输出JSON中包含原始Markdown文本（可选）
- `--test`: 测试Gemini API连接（可选）

## 示例

### 转换BBVA银行对账单

```bash
python md_to_json.py -i "D:\LLM\1.OCR模型调研对比\Gemini3模型解析BBVA JUN-JUL真实1-MSN20251016154.md" -o "bbva_output.json"
```

## JSON输出格式

输出的JSON包含以下结构：

```json
{
  "metadata": {
    "source_file": "原始文件路径",
    "processed_at": "处理时间戳",
    "model_used": "使用的模型",
    "total_pages": "总页数（如果检测到）"
  },
  "document_type": "文档类型（如bank_statement、report等）",
  "content": {
    "sections": [
      {
        "section_type": "分区类型",
        "title": "分区标题",
        "data": {
          // 结构化数据
        },
        "subsections": [
          // 嵌套子分区
        ]
      }
    ]
  }
}
```

## 项目结构

```
d:\GEMINI_MD_JSON_BBVA_PDF\
├── md_to_json.py          # 主程序入口
├── config.py              # 配置管理
├── markdown_loader.py     # Markdown加载器
├── gemini_client.py       # Gemini API客户端
├── json_generator.py      # JSON生成器
├── requirements.txt       # 依赖列表
├── .env.example          # 环境变量模板
└── README.md             # 本文件
```

## 环境变量配置

在 `.env` 文件中可配置：

```bash
# Gemini API密钥（必需）
GEMINI_API_KEY=your_api_key

# Gemini模型选择（可选，默认：gemini-2.0-flash-exp）
GEMINI_MODEL=gemini-2.0-flash-exp

# JSON缩进（可选，默认：2）
JSON_INDENT=2

# 包含原始文本（可选，默认：false）
INCLUDE_RAW_TEXT=true
```

## 常见问题

### Q: 如何获取Gemini API密钥？

A: 访问 [Google AI Studio](https://makersuite.google.com/app/apikey) 获取API密钥。

### Q: 支持哪些Markdown文件？

A: 支持任意 `.md` 或 `.markdown` 文件，系统会自动检测文档类型。

### Q: 如何处理大文件？

A: 系统会自动处理编码和预处理，支持多种编码格式（UTF-8、GBK、GB2312等）。

### Q: JSON输出的结构是固定的吗？

A: 不是。Gemini会根据文档内容智能创建合适的结构，适应不同类型的文档。

## 技术支持

如遇问题，请检查：

1. ✓ Gemini API密钥是否正确设置
2. ✓ 网络连接是否正常
3. ✓ Python版本是否 >= 3.8
4. ✓ 依赖是否正确安装

## 许可证

本项目仅供学习和研究使用。
