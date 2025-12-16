from pathlib import Path
from typing import Optional, Type
from app.parsers.base import BaseParser
from app.parsers.javascript import JavascriptParser
from app.parsers.typescript import TypescriptParser

# Mapping of extension to Parser class
PARSERS = {
    '.js': JavascriptParser,
    '.jsx': JavascriptParser,
    '.mjs': JavascriptParser,
    '.cjs': JavascriptParser,
    '.ts': TypescriptParser, 
    '.tsx': TypescriptParser,
}

class ParserManager:
    _instances = {}

    @classmethod
    def get_parser(cls, file_path: str) -> Optional[BaseParser]:
        ext = Path(file_path).suffix.lower()
        parser_cls = PARSERS.get(ext)
        
        if not parser_cls:
            return None
            
        if parser_cls not in cls._instances:
            cls._instances[parser_cls] = parser_cls()
            
        return cls._instances[parser_cls]
