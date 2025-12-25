"""
JSON generator with schema validation and formatting
"""
import json
from datetime import datetime
from typing import Dict, Any, Optional
from pathlib import Path


class JsonGenerator:
    """Generates and validates structured JSON output"""
    
    def __init__(self, include_raw_text: bool = False, indent: int = 2):
        """
        Initialize JSON generator
        
        Args:
            include_raw_text: Whether to include raw markdown in output
            indent: JSON indentation level
        """
        self.include_raw_text = include_raw_text
        self.indent = indent
    
    def generate(
        self, 
        gemini_result: Dict[str, Any],
        source_file: str,
        raw_markdown: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Generate final JSON structure with metadata
        
        Args:
            gemini_result: Structured data from Gemini
            source_file: Source markdown file name
            raw_markdown: Original markdown content (optional)
            
        Returns:
            Complete JSON structure
        """
        # Build metadata
        metadata = {
            'source_file': source_file,
            'processed_at': datetime.now().isoformat(),
            'model_used': 'gemini-api',
        }
        
        # Count pages if present in content
        total_pages = self._count_pages(gemini_result)
        if total_pages > 0:
            metadata['total_pages'] = total_pages
        
        # Build final structure
        final_json = {
            'metadata': metadata,
            **gemini_result  # Merge Gemini's structured output
        }
        
        # Add raw text if requested
        if self.include_raw_text and raw_markdown:
            final_json['raw_text'] = raw_markdown
        
        # Validate the structure
        self._validate(final_json)
        
        return final_json
    
    def save(self, data: Dict[str, Any], output_path: str) -> None:
        """
        Save JSON to file
        
        Args:
            data: JSON data to save
            output_path: Output file path
        """
        output_file = Path(output_path)
        
        # Ensure directory exists
        output_file.parent.mkdir(parents=True, exist_ok=True)
        
        # Write JSON with proper formatting
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(
                data, 
                f, 
                ensure_ascii=False,  # Preserve non-ASCII characters
                indent=self.indent,
                sort_keys=False
            )
        
        file_size = output_file.stat().st_size
        print(f"✓ Saved JSON to: {output_file}")
        print(f"  File size: {file_size:,} bytes")
    
    def to_string(self, data: Dict[str, Any]) -> str:
        """
        Convert data to JSON string
        
        Args:
            data: JSON data
            
        Returns:
            Formatted JSON string
        """
        return json.dumps(
            data,
            ensure_ascii=False,
            indent=self.indent,
            sort_keys=False
        )
    
    def _count_pages(self, data: Dict[str, Any]) -> int:
        """
        Count number of pages in the document
        
        Args:
            data: Structured data
            
        Returns:
            Number of pages found
        """
        page_count = 0
        
        def search_dict(obj):
            nonlocal page_count
            if isinstance(obj, dict):
                # Look for page indicators
                if 'page' in str(obj).lower() or 'pagina' in str(obj).lower():
                    for key, value in obj.items():
                        if 'page' in key.lower() and isinstance(value, (int, str)):
                            try:
                                num = int(str(value).split('/')[-1].strip())
                                page_count = max(page_count, num)
                            except:
                                pass
                
                for value in obj.values():
                    search_dict(value)
            elif isinstance(obj, list):
                for item in obj:
                    search_dict(item)
        
        search_dict(data)
        return page_count
    
    def _validate(self, data: Dict[str, Any]) -> bool:
        """
        Validate JSON structure
        
        Args:
            data: JSON data to validate
            
        Returns:
            True if valid
            
        Raises:
            ValueError: If structure is invalid
        """
        # Check required top-level keys
        if 'metadata' not in data:
            raise ValueError("Missing 'metadata' key in JSON structure")
        
        metadata = data['metadata']
        required_metadata = ['source_file', 'processed_at']
        
        for key in required_metadata:
            if key not in metadata:
                raise ValueError(f"Missing required metadata key: {key}")
        
        # Check for content
        if 'content' not in data and 'document_type' not in data:
            print("⚠ Warning: JSON structure doesn't contain 'content' or 'document_type'")
        
        # Ensure the data is JSON serializable
        try:
            json.dumps(data)
        except (TypeError, ValueError) as e:
            raise ValueError(f"Data is not JSON serializable: {str(e)}")
        
        return True
    
    def get_stats(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Get statistics about the generated JSON
        
        Args:
            data: JSON data
            
        Returns:
            Statistics dictionary
        """
        json_str = self.to_string(data)
        
        stats = {
            'total_size_bytes': len(json_str.encode('utf-8')),
            'total_size_kb': len(json_str.encode('utf-8')) / 1024,
            'total_lines': len(json_str.split('\n')),
        }
        
        # Count sections if present
        if 'content' in data and 'sections' in data['content']:
            stats['section_count'] = len(data['content']['sections'])
        
        return stats
