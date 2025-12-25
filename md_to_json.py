#!/usr/bin/env python
"""
Markdown to JSON Converter - Main CLI Application

将任意Markdown文件转换为结构化JSON，确保零信息丢失和清晰的层次结构。
"""
import sys
import argparse
from pathlib import Path
from typing import Optional

from markdown_loader import MarkdownLoader
from gemini_client import GeminiClient
from json_generator import JsonGenerator
from config import config


def print_banner():
    """Print application banner"""
    print("=" * 70)
    print("  Markdown to JSON Converter")
    print("  使用Gemini API智能解析Markdown文档")
    print("=" * 70)
    print()


def convert_markdown_to_json(
    input_file: str,
    output_file: str,
    include_raw: bool = False
) -> bool:
    """
    Convert a markdown file to structured JSON
    
    Args:
        input_file: Path to input markdown file
        output_file: Path to output JSON file
        include_raw: Whether to include raw markdown in output
        
    Returns:
        True if successful
    """
    try:
        # Step 1: Load markdown file
        print(f"[1/4] 加载Markdown文件...")
        loader = MarkdownLoader(input_file)
        print(f"      文件: {loader.file_path}")
        markdown_content = loader.load()
        print(f"      大小: {len(markdown_content):,} 字符")
        print()
        
        # Step 2: Parse with Gemini
        print(f"[2/4] 使用Gemini解析文档...")
        client = GeminiClient()
        gemini_result = client.parse_markdown_to_json(
            markdown_content,
            loader.file_name
        )
        print()
        
        # Step 3: Generate final JSON
        print(f"[3/4] 生成结构化JSON...")
        generator = JsonGenerator(
            include_raw_text=include_raw or config.include_raw_text,
            indent=config.json_indent
        )
        final_json = generator.generate(
            gemini_result,
            source_file=str(loader.file_path),
            raw_markdown=markdown_content if include_raw else None
        )
        
        # Get statistics
        stats = generator.get_stats(final_json)
        print(f"      JSON大小: {stats['total_size_kb']:.2f} KB")
        print(f"      总行数: {stats['total_lines']:,}")
        if 'section_count' in stats:
            print(f"      分区数量: {stats['section_count']}")
        print()
        
        # Step 4: Save to file
        print(f"[4/4] 保存JSON文件...")
        generator.save(final_json, output_file)
        print()
        
        print("✓" * 35)
        print("转换成功完成!")
        print(f"输出文件: {output_file}")
        print("✓" * 35)
        
        return True
        
    except FileNotFoundError as e:
        print(f"\n✗ 错误: 文件未找到 - {str(e)}")
        return False
    except ValueError as e:
        print(f"\n✗ 错误: {str(e)}")
        return False
    except Exception as e:
        print(f"\n✗ 未预期的错误: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Main entry point"""
    print_banner()
    
    # Parse command line arguments
    parser = argparse.ArgumentParser(
        description='将Markdown文件转换为结构化JSON',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例用法:
  python md_to_json.py -i document.md -o output.json
  python md_to_json.py -i document.md -o output.json --include-raw
  
环境变量:
  需要设置 GEMINI_API_KEY 环境变量（可通过 .env 文件配置）
        """
    )
    
    parser.add_argument(
        '-i', '--input',
        required=True,
        help='输入Markdown文件路径'
    )
    
    parser.add_argument(
        '-o', '--output',
        required=True,
        help='输出JSON文件路径'
    )
    
    parser.add_argument(
        '--include-raw',
        action='store_true',
        help='在输出JSON中包含原始Markdown文本'
    )
    
    parser.add_argument(
        '--test',
        action='store_true',
        help='测试Gemini API连接'
    )
    
    args = parser.parse_args()
    
    # Test mode
    if args.test:
        print("测试Gemini API连接...")
        try:
            client = GeminiClient()
            if client.test_connection():
                print("✓ 连接成功!")
                return 0
            else:
                print("✗ 连接失败!")
                return 1
        except Exception as e:
            print(f"✗ 连接错误: {str(e)}")
            return 1
    
    # Convert mode
    success = convert_markdown_to_json(
        args.input,
        args.output,
        args.include_raw
    )
    
    return 0 if success else 1


if __name__ == '__main__':
    sys.exit(main())
