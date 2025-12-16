from typing import List
import tree_sitter_typescript as ts_ts
from tree_sitter import Language, Parser as TSParser
from app.parsers.base import BaseParser, ImportRef

class TypescriptParser(BaseParser):
    def __init__(self):
        # Load the TS language grammar
        TS_LANGUAGE = Language(ts_ts.language_typescript())
        self.parser = TSParser(TS_LANGUAGE)
        
        # Query to find imports in TS
        # Same structure as JS usually, but grammar handles types
        query_scm = """
        (import_statement
            source: (string (string_fragment) @import_source)
        )
        """
        self.query = TS_LANGUAGE.query(query_scm)

    def parse(self, content: bytes) -> List[ImportRef]:
        tree = self.parser.parse(content)
        captures = self.query.captures(tree.root_node)
        
        imports = []
        for node, capture_name in captures:
            if capture_name == "import_source":
                module_name = node.text.decode('utf-8')
                imports.append(ImportRef(
                    module=module_name,
                    start_line=node.start_point.row + 1,
                    end_line=node.end_point.row + 1
                ))
                
        return imports
