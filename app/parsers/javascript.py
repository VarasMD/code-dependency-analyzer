from typing import List
import tree_sitter_javascript as ts_js
from tree_sitter import Language, Parser as TSParser
from app.parsers.base import BaseParser, ImportRef

class JavascriptParser(BaseParser):
    def __init__(self):
        JS_LANGUAGE = Language(ts_js.language())
        self.parser = TSParser(JS_LANGUAGE)
        
        # Query to find imports:
        # 1. import ... from 'source'
        # 2. require('source')
        query_scm = """
        (import_statement
            source: (string (string_fragment) @import_source)
        )
        (call_expression
            function: (identifier) @func_name
            arguments: (arguments (string (string_fragment) @require_source))
            (#eq? @func_name "require")
        )
        """
        self.query = JS_LANGUAGE.query(query_scm)

    def parse(self, content: bytes) -> List[ImportRef]:
        tree = self.parser.parse(content)
        captures = self.query.captures(tree.root_node)
        
        imports = []
        for node, capture_name in captures:
            if capture_name in ["import_source", "require_source"]:
                # text is bytes, decode to str
                module_name = node.text.decode('utf-8')
                imports.append(ImportRef(
                    module=module_name,
                    start_line=node.start_point.row + 1,
                    end_line=node.end_point.row + 1
                ))
                
        return imports
