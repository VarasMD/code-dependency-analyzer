from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import List, Optional

@dataclass
class ImportRef:
    module: str
    start_line: int
    end_line: int

class BaseParser(ABC):
    @abstractmethod
    def parse(self, content: bytes) -> List[ImportRef]:
        """
        Parses file content and returns a list of imports.
        """
        pass
