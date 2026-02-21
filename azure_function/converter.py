# Copy of converter from backend for Azure Function
import re
from typing import Dict, List

class ACCToLiquidConverter:
    """
    Converts Adobe Campaign Classic (ACC) scriptlet syntax to Braze LIQUID syntax.
    """
    
    def __init__(self):
        self.conversion_log = []
    
    def convert(self, html_content: str) -> Dict:
        """
        Main conversion method that processes ACC HTML and converts to LIQUID.
        Returns dict with converted HTML and conversion log.
        """
        self.conversion_log = []
        converted = html_content
        
        # Convert in order of complexity
        converted = self._convert_simple_fields(converted)
        converted = self._convert_conditionals(converted)
        converted = self._convert_loops(converted)
        converted = self._convert_includes(converted)
        converted = self._convert_value_directives(converted)
        
        return {
            'original': html_content,
            'converted': converted,
            'log': self.conversion_log,
            'changes_count': len(self.conversion_log)
        }
    
    def _log_conversion(self, from_syntax: str, to_syntax: str, description: str):
        """Log conversion for tracking"""
        self.conversion_log.append({
            'from': from_syntax,
            'to': to_syntax,
            'description': description
        })
    
    def _convert_simple_fields(self, html: str) -> str:
        pattern = r'<%=\s*([\w.]+)\s*%>'
        
        def replace_field(match):
            field_path = match.group(1)
            field_parts = field_path.split('.')
            field_name = field_parts[-1]
            field_name = re.sub(r'(?<!^)(?=[A-Z])', '_', field_name).lower()
            liquid_syntax = f'{{{{ ${{{field_name}}} }}}}'
            self._log_conversion(match.group(0), liquid_syntax, f"Converted ACC field '{field_path}' to LIQUID")
            return liquid_syntax
        
        return re.sub(pattern, replace_field, html)
    
    def _convert_conditionals(self, html: str) -> str:
        html = re.sub(r'<%\s*if\s*\(\s*(.+?)\s*\)\s*{\s*%>', lambda m: self._convert_if_condition(m), html)
        html = re.sub(r'<%\s*}\s*else\s*if\s*\(\s*(.+?)\s*\)\s*{\s*%>', lambda m: self._convert_elsif_condition(m), html)
        html = re.sub(r'<%\s*}\s*else\s*{\s*%>', lambda m: self._convert_else(m), html)
        html = re.sub(r'<%\s*}\s*%>', lambda m: self._convert_endif(m), html)
        return html
    
    def _convert_if_condition(self, match):
        condition = match.group(1)
        condition = condition.replace('==', '==').replace('!=', '!=')
        condition = condition.replace('&&', 'and').replace('||', 'or')
        condition = re.sub(r'([\w.]+)', self._convert_condition_field, condition)
        liquid_syntax = f'{{% if {condition} %}}'
        self._log_conversion(match.group(0), liquid_syntax, "Converted if condition")
        return liquid_syntax
    
    def _convert_elsif_condition(self, match):
        condition = match.group(1)
        condition = condition.replace('==', '==').replace('!=', '!=')
        condition = condition.replace('&&', 'and').replace('||', 'or')
        condition = re.sub(r'([\w.]+)', self._convert_condition_field, condition)
        liquid_syntax = f'{{% elsif {condition} %}}'
        self._log_conversion(match.group(0), liquid_syntax, "Converted elsif condition")
        return liquid_syntax
    
    def _convert_else(self, match):
        liquid_syntax = '{% else %}'
        self._log_conversion(match.group(0), liquid_syntax, "Converted else")
        return liquid_syntax
    
    def _convert_endif(self, match):
        liquid_syntax = '{% endif %}'
        self._log_conversion(match.group(0), liquid_syntax, "Converted endif")
        return liquid_syntax
    
    def _convert_condition_field(self, match):
        field = match.group(0)
        if field.startswith('"') or field.startswith("'") or field.isdigit():
            return field
        if field in ['and', 'or', 'not']:
            return field
        if '.' in field:
            parts = field.split('.')
            field_name = parts[-1]
            field_name = re.sub(r'(?<!^)(?=[A-Z])', '_', field_name).lower()
            return f'${{{field_name}}}'
        return field
    
    def _convert_loops(self, html: str) -> str:
        pattern = r'<%@\s*foreach\s+object="([^"]+)"\s+item="([^"]+)"\s*%>'
        
        def replace_foreach(match):
            object_name = match.group(1)
            item_name = match.group(2)
            liquid_syntax = f'{{% for {item_name} in {object_name} %}}'
            self._log_conversion(match.group(0), liquid_syntax, f"Converted foreach loop")
            return liquid_syntax
        
        html = re.sub(pattern, replace_foreach, html)
        html = re.sub(r'<%@\s*end\s*%>', lambda m: self._convert_endfor(m), html)
        return html
    
    def _convert_endfor(self, match):
        liquid_syntax = '{% endfor %}'
        self._log_conversion(match.group(0), liquid_syntax, "Converted endfor")
        return liquid_syntax
    
    def _convert_includes(self, html: str) -> str:
        pattern = r'<%@\s*include\s+view="([^"]+)"\s*%>'
        
        def replace_include(match):
            block_name = match.group(1)
            liquid_syntax = f'{{{{ content_blocks.${{{block_name}}} }}}}'
            self._log_conversion(match.group(0), liquid_syntax, f"Converted include to content block reference")
            return liquid_syntax
        
        return re.sub(pattern, replace_include, html)
    
    def _convert_value_directives(self, html: str) -> str:
        pattern = r'<%@\s*value\s+object="([^"]+)"\s+xpath="@([^"]+)"\s*%>'
        
        def replace_value(match):
            object_name = match.group(1)
            field_name = match.group(2)
            liquid_syntax = f'{{{{ {object_name}.{field_name} }}}}'
            self._log_conversion(match.group(0), liquid_syntax, f"Converted value directive")
            return liquid_syntax
        
        return re.sub(pattern, replace_value, html)
