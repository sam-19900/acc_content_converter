import re
from bs4 import BeautifulSoup
from typing import Dict, List, Tuple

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
        """
        Convert simple field insertions.
        ACC: <%= recipient.firstName %>
        LIQUID: {{ ${first_name} }}
        """
        pattern = r'<%=\s*([\w.]+)\s*%>'
        
        def replace_field(match):
            field_path = match.group(1)
            # Extract field name (last part after dot)
            field_parts = field_path.split('.')
            field_name = field_parts[-1]
            
            # Convert camelCase to snake_case
            field_name = re.sub(r'(?<!^)(?=[A-Z])', '_', field_name).lower()
            
            liquid_syntax = f'{{{{ ${{{field_name}}} }}}}'
            self._log_conversion(
                match.group(0),
                liquid_syntax,
                f"Converted ACC field '{field_path}' to LIQUID"
            )
            return liquid_syntax
        
        return re.sub(pattern, replace_field, html)
    
    def _convert_conditionals(self, html: str) -> str:
        """
        Convert conditional statements.
        ACC: <% if (condition) { %> ... <% } else { %> ... <% } %>
        LIQUID: {% if condition %} ... {% else %} ... {% endif %}
        """
        # Convert if statements
        html = re.sub(
            r'<%\s*if\s*\(\s*(.+?)\s*\)\s*{\s*%>',
            lambda m: self._convert_if_condition(m),
            html
        )
        
        # Convert else if
        html = re.sub(
            r'<%\s*}\s*else\s*if\s*\(\s*(.+?)\s*\)\s*{\s*%>',
            lambda m: self._convert_elsif_condition(m),
            html
        )
        
        # Convert else
        html = re.sub(
            r'<%\s*}\s*else\s*{\s*%>',
            lambda m: self._convert_else(m),
            html
        )
        
        # Convert closing braces
        html = re.sub(
            r'<%\s*}\s*%>',
            lambda m: self._convert_endif(m),
            html
        )
        
        return html
    
    def _convert_if_condition(self, match):
        condition = match.group(1)
        # Convert JS operators to LIQUID
        condition = condition.replace('==', '==').replace('!=', '!=')
        condition = condition.replace('&&', 'and').replace('||', 'or')
        # Convert field references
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
        # Skip if it's a string literal or number
        if field.startswith('"') or field.startswith("'") or field.isdigit():
            return field
        # Skip logical operators
        if field in ['and', 'or', 'not']:
            return field
        
        if '.' in field:
            parts = field.split('.')
            field_name = parts[-1]
            field_name = re.sub(r'(?<!^)(?=[A-Z])', '_', field_name).lower()
            return f'${{{field_name}}}'
        return field
    
    def _convert_loops(self, html: str) -> str:
        """
        Convert loop statements.
        ACC: <%@ foreach object="list" item="item" %> ... <%@ end %>
        LIQUID: {% for item in list %} ... {% endfor %}
        """
        # Convert foreach loops
        pattern = r'<%@\s*foreach\s+object="([^"]+)"\s+item="([^"]+)"\s*%>'
        
        def replace_foreach(match):
            object_name = match.group(1)
            item_name = match.group(2)
            liquid_syntax = f'{{% for {item_name} in {object_name} %}}'
            self._log_conversion(match.group(0), liquid_syntax, f"Converted foreach loop")
            return liquid_syntax
        
        html = re.sub(pattern, replace_foreach, html)
        
        # Convert end tags
        html = re.sub(
            r'<%@\s*end\s*%>',
            lambda m: self._convert_endfor(m),
            html
        )
        
        return html
    
    def _convert_endfor(self, match):
        liquid_syntax = '{% endfor %}'
        self._log_conversion(match.group(0), liquid_syntax, "Converted endfor")
        return liquid_syntax
    
    def _convert_includes(self, html: str) -> str:
        """
        Convert include directives.
        ACC: <%@ include view="blockname" %>
        LIQUID: {% include 'blockname' %} or content block reference
        """
        pattern = r'<%@\s*include\s+view="([^"]+)"\s*%>'
        
        def replace_include(match):
            block_name = match.group(1)
            liquid_syntax = f'{{{{ content_blocks.${{{block_name}}} }}}}'
            self._log_conversion(
                match.group(0),
                liquid_syntax,
                f"Converted include to content block reference"
            )
            return liquid_syntax
        
        return re.sub(pattern, replace_include, html)
    
    def _convert_value_directives(self, html: str) -> str:
        """
        Convert value directives.
        ACC: <%@ value object="article" xpath="@id" %>
        LIQUID: {{ article.id }}
        """
        pattern = r'<%@\s*value\s+object="([^"]+)"\s+xpath="@([^"]+)"\s*%>'
        
        def replace_value(match):
            object_name = match.group(1)
            field_name = match.group(2)
            liquid_syntax = f'{{{{ {object_name}.{field_name} }}}}'
            self._log_conversion(
                match.group(0),
                liquid_syntax,
                f"Converted value directive"
            )
            return liquid_syntax
        
        return re.sub(pattern, replace_value, html)


def create_sample_acc_templates() -> List[Dict]:
    """
    Create sample Adobe Campaign Classic templates for testing.
    """
    return [
        {
            'id': 'tpl_001',
            'name': 'Welcome Email',
            'description': 'Welcome email with personalized greeting',
            'content': '''<!DOCTYPE html>
<html>
<head>
    <title>Welcome</title>
</head>
<body>
    <h1>Welcome <%= recipient.firstName %> <%= recipient.lastName %>!</h1>
    <p>Dear <%= recipient.firstName %>,</p>
    <p>Thank you for joining us from <%= recipient.city %>.</p>
    <% if (recipient.isPremium) { %>
        <p>As a premium member, you get exclusive benefits!</p>
    <% } else { %>
        <p>Upgrade to premium for exclusive benefits.</p>
    <% } %>
</body>
</html>'''
        },
        {
            'id': 'tpl_002',
            'name': 'Product Recommendations',
            'description': 'Email with product list',
            'content': '''<!DOCTYPE html>
<html>
<body>
    <h2>Hi <%= recipient.firstName %>,</h2>
    <p>Here are some products you might like:</p>
    <%@ foreach object="productList" item="product" %>
        <div class="product">
            <h3><%@ value object="product" xpath="@name" %></h3>
            <p>Price: $<%@ value object="product" xpath="@price" %></p>
        </div>
    <%@ end %>
</body>
</html>'''
        },
        {
            'id': 'tpl_003',
            'name': 'Newsletter Header Block',
            'description': 'Reusable header content block',
            'content': '''<div class="header">
    <img src="logo.png" alt="Company Logo" />
    <% if (recipient.country == "Germany") { %>
        <p>Guten Tag <%= recipient.firstName %>!</p>
    <% } else if (recipient.country == "France") { %>
        <p>Bonjour <%= recipient.firstName %>!</p>
    <% } else { %>
        <p>Hello <%= recipient.firstName %>!</p>
    <% } %>
    <%@ include view="navigationBlock" %>
</div>'''
        }
    ]
