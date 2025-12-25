"""
Configuration management for Markdown to JSON converter
"""
import os
from typing import Optional
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Config:
    """Configuration class for managing API keys and settings"""
    
    def __init__(self):
        self.gemini_api_key: str = os.getenv('GEMINI_API_KEY', '')
        self.gemini_model: str = os.getenv('GEMINI_MODEL', 'gemini-2.0-flash-exp')
        self.json_indent: int = int(os.getenv('JSON_INDENT', '2'))
        self.include_raw_text: bool = os.getenv('INCLUDE_RAW_TEXT', 'false').lower() == 'true'
        
        # Temperature for Gemini model (lower = more deterministic)
        self.temperature: float = 0.1
        
        # Maximum tokens for response - increased for complete extraction
        self.max_output_tokens: int = 32768
        
    def validate(self) -> bool:
        """Validate configuration settings"""
        if not self.gemini_api_key:
            raise ValueError(
                "GEMINI_API_KEY environment variable is not set. "
                "Please create a .env file based on .env.example"
            )
        return True
    
    def __repr__(self) -> str:
        return (
            f"Config(model={self.gemini_model}, "
            f"json_indent={self.json_indent}, "
            f"include_raw_text={self.include_raw_text})"
        )


# Global config instance
config = Config()
