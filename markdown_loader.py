"""
Markdown file loader with preprocessing capabilities
"""
import os
from pathlib import Path
from typing import Optional


class MarkdownLoader:
    """Loads and preprocesses markdown files"""
    
    def __init__(self, file_path: str):
        self.file_path = Path(file_path)
        self._content: Optional[str] = None
        
    def load(self) -> str:
        """
        Load markdown file with proper encoding handling
        
        Returns:
            str: The markdown content
            
        Raises:
            FileNotFoundError: If file doesn't exist
            ValueError: If file is not a markdown file
        """
        if not self.file_path.exists():
            raise FileNotFoundError(f"File not found: {self.file_path}")
        
        if self.file_path.suffix.lower() not in ['.md', '.markdown']:
            raise ValueError(f"File must be a markdown file: {self.file_path}")
        
        # Try multiple encodings
        encodings = ['utf-8', 'utf-8-sig', 'gbk', 'gb2312', 'latin-1']
        
        for encoding in encodings:
            try:
                with open(self.file_path, 'r', encoding=encoding) as f:
                    self._content = f.read()
                print(f"✓ Successfully loaded file using {encoding} encoding")
                break
            except UnicodeDecodeError:
                continue
        
        if self._content is None:
            raise ValueError(f"Failed to load file with any supported encoding: {self.file_path}")
        
        # Preprocess the content
        self._content = self._preprocess(self._content)
        
        return self._content
    
    def _preprocess(self, content: str) -> str:
        """
        Preprocess markdown content
        
        Args:
            content: Raw markdown content
            
        Returns:
            Preprocessed content
        """
        # Normalize line endings
        content = content.replace('\r\n', '\n').replace('\r', '\n')
        
        # Remove excessive blank lines (keep max 2 consecutive)
        lines = content.split('\n')
        processed_lines = []
        blank_count = 0
        
        for line in lines:
            if line.strip() == '':
                blank_count += 1
                if blank_count <= 2:
                    processed_lines.append(line)
            else:
                blank_count = 0
                processed_lines.append(line)
        
        return '\n'.join(processed_lines)
    
    @property
    def content(self) -> Optional[str]:
        """Get the loaded content"""
        return self._content
    
    @property
    def file_name(self) -> str:
        """Get the file name"""
        return self.file_path.name
    
    @property
    def file_size(self) -> int:
        """Get file size in bytes"""
        return self.file_path.stat().st_size if self.file_path.exists() else 0
    
    def __repr__(self) -> str:
        return f"MarkdownLoader(file={self.file_name}, size={self.file_size} bytes)"
