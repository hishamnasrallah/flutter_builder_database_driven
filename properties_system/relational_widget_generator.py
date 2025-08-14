# generator/relational_widget_generator.py

from typing import Optional, List, Dict, Any
from django.db.models import Prefetch
import json

from properties_system.models import (
    DynamicPageComponent, DynamicComponentPropertyInstance,
    WidgetProperty, WidgetType
)


class RelationalWidgetGenerator:
    """
    Generates Flutter widget code from the relational database structure.
    Replaces JSON-based generation with direct database queries.
    """

    def __init__(self):
        self.indent_size = 2
        self.import_statements = set()
        self.custom_widgets = {}
        self.generated_widgets = {}

    def generate_page(self, page) -> str:
        """Generate complete Flutter page code"""
        # Reset for new page
        self.import_statements = {
            "import 'package:flutter/material.dart';",
        }

        # Get root components
        root_components = page.components.filter(
            parent_component__isnull=True
        ).prefetch_related(
            Prefetch('property_instances',
                     queryset=DynamicComponentPropertyInstance.objects.select_related(
                         'property', 'value_related_component'
                     ).prefetch_related('value_related_components_list')),
            'child_components'
        ).order_by('sort_order')

        # Generate body widget
        if root_components.count() == 1:
            body_code = self.generate_widget(root_components.first(), indent=3)
        else:
            # Multiple root components - wrap in Column
            children_code = ',\n'.join([
                self.generate_widget(comp, indent=4)
                for comp in root_components
            ])
            body_code = f'''Column(
          children: [
{children_code}
          ],
        )'''

        # Build complete page
        page_name = self._to_pascal_case(page.name)

        code = '\n'.join(sorted(self.import_statements)) + '\n\n'
        code += f'''class {page_name} extends StatelessWidget {{
  const {page_name}({{Key? key}}) : super(key: key);

  @override
  Widget build(BuildContext context) {{
    return Scaffold(
      body: {body_code},
    );
  }}
}}'''

        return code

    def generate_widget(self, component: DynamicPageComponent, indent: int = 0) -> str:
        """Generate Flutter widget code for a component"""
        if not component:
            return 'Container()'

        # Check if already generated (for reusable components)
        if component.id in self.generated_widgets:
            return self.generated_widgets[component.id]

        widget_type = component.widget_type
        indent_str = ' ' * (indent * self.indent_size)

        # Get all property instances
        properties = self._get_component_properties(component)

        # Handle different widget types
        if widget_type.is_layout_widget:
            code = self._generate_layout_widget(component, properties, indent)
        elif widget_type.name in ['TextStyle', 'BoxDecoration', 'EdgeInsets']:
            code = self._generate_property_object(component, properties, indent)
        else:
            code = self._generate_standard_widget(component, properties, indent)

        # Cache if it's a template
        if component.is_template:
            self.generated_widgets[component.id] = code

        return code

    def _get_component_properties(self, component: DynamicPageComponent) -> Dict[str, Any]:
        """Get all properties for a component as a dictionary"""
        properties = {}

        for prop_instance in component.property_instances.all():
            prop = prop_instance.property
            value = self._get_property_value(prop_instance)

            if value is not None:
                properties[prop.name] = value

        return properties

    def _get_property_value(self, prop_instance: DynamicComponentPropertyInstance) -> Any:
        """Extract the actual value from a property instance"""
        prop = prop_instance.property

        if prop.property_type == 'string':
            if prop_instance.is_expression:
                return prop_instance.value_string  # Return as-is for expressions
            return f"'{prop_instance.value_string}'" if prop_instance.value_string else None

        elif prop.property_type == 'integer':
            return prop_instance.value_integer

        elif prop.property_type == 'float':
            return prop_instance.value_float

        elif prop.property_type == 'boolean':
            return 'true' if prop_instance.value_boolean else 'false'

        elif prop.property_type == 'color':
            color = prop_instance.value_color or prop_instance.value_string
            if color:
                if color.startswith('#'):
                    # Convert hex to Flutter Color
                    return f"Color(0xFF{color[1:]})"
                elif color.startswith('Colors.'):
                    return color
                else:
                    return f"Colors.{color}"
            return None

        elif prop.property_type == 'enum':
            value = prop_instance.value_string
            if value and not value.startswith(prop.dart_type):
                # Add enum prefix if not present
                return f"{prop.dart_type}.{value}"
            return value

        elif prop.property_type == 'icon':
            icon_name = prop_instance.value_string
            if icon_name:
                return f"Icons.{icon_name}"
            return None

        elif prop.property_type == 'related_component':
            # Recursively generate code for related component
            if prop_instance.value_related_component:
                return self.generate_widget(prop_instance.value_related_component, indent=0)
            return None

        elif prop.property_type == 'related_components_list':
            # Generate list of widgets
            components = prop_instance.value_related_components_list.all().order_by('sort_order')
            if components:
                return [self.generate_widget(comp, indent=0) for comp in components]
            return None

        elif prop.property_type == 'edge_insets':
            return prop_instance.value_string  # Should already be formatted

        elif prop.property_type == 'alignment':
            return prop_instance.value_string

        elif prop.property_type == 'function':
            return prop_instance.value_string  # Raw Dart code

        else:
            return prop_instance.value_string

    def _generate_standard_widget(self, component: DynamicPageComponent,
                                  properties: Dict[str, Any], indent: int) -> str:
        """Generate code for standard widgets"""
        widget_name = component.widget_type.flutter_class
        indent_str = ' ' * (indent * self.indent_size)

        # Handle widgets with required positional parameters
        if widget_name == 'Text':
            text_data = properties.pop('data', "''")
            if not properties:
                return f"{indent_str}Text({text_data})"

            props_code = self._format_properties(properties, indent + 1)
            return f'''{indent_str}Text(
{indent_str}  {text_data},
{props_code}
{indent_str})'''

        elif widget_name == 'Icon':
            icon_data = properties.pop('icon', 'Icons.help')
            if not properties:
                return f"{indent_str}Icon({icon_data})"

            props_code = self._format_properties(properties, indent + 1)
            return f'''{indent_str}Icon(
{indent_str}  {icon_data},
{props_code}
{indent_str})'''

        # Handle standard widgets with named parameters only
        else:
            if not properties:
                return f"{indent_str}{widget_name}()"

            props_code = self._format_properties(properties, indent + 1)
            return f'''{indent_str}{widget_name}(
{props_code}
{indent_str})'''

    def _generate_layout_widget(self, component: DynamicPageComponent,
                                properties: Dict[str, Any], indent: int) -> str:
        """Generate code for layout widgets (Column, Row, Stack, etc.)"""
        widget_name = component.widget_type.flutter_class
        indent_str = ' ' * (indent * self.indent_size)

        # Get children
        children = component.child_components.all().order_by('sort_order')

        # Handle children property
        if 'children' in properties:
            # Children from property (for dynamic lists)
            children_list = properties.pop('children')
        elif children.exists():
            # Children from database relationships
            children_list = [
                self.generate_widget(child, indent + 2)
                for child in children
            ]
        else:
            children_list = []

        # Format children
        if children_list:
            children_code = ',\n'.join(children_list)
            properties['children'] = f'''[
{children_code}
{indent_str}  ]'''

        # Generate widget
        if not properties:
            return f"{indent_str}{widget_name}()"

        props_code = self._format_properties(properties, indent + 1, raw_values=['children'])
        return f'''{indent_str}{widget_name}(
{props_code}
{indent_str})'''

    def _generate_property_object(self, component: DynamicPageComponent,
                                  properties: Dict[str, Any], indent: int) -> str:
        """Generate code for property objects (TextStyle, BoxDecoration, etc.)"""
        object_name = component.widget_type.flutter_class
        indent_str = ' ' * (indent * self.indent_size)

        if not properties:
            return f"{object_name}()"

        # Special handling for EdgeInsets
        if object_name == 'EdgeInsets':
            if 'all' in properties:
                return f"EdgeInsets.all({properties['all']})"
            elif 'symmetric' in properties:
                sym = properties['symmetric']
                return f"EdgeInsets.symmetric(horizontal: {sym.get('horizontal', 0)}, vertical: {sym.get('vertical', 0)})"
            else:
                return f"EdgeInsets.only(left: {properties.get('left', 0)}, top: {properties.get('top', 0)}, right: {properties.get('right', 0)}, bottom: {properties.get('bottom', 0)})"

        # Standard property objects
        props_code = self._format_properties(properties, indent + 1)
        if '\n' in props_code:
            return f'''{object_name}(
{props_code}
{indent_str})'''
        else:
            # Single line for simple objects
            props_simple = ', '.join([f"{k}: {v}" for k, v in properties.items() if v is not None])
            return f"{object_name}({props_simple})"

    def _format_properties(self, properties: Dict[str, Any], indent: int,
                           raw_values: List[str] = None) -> str:
        """Format properties for widget constructors"""
        if not properties:
            return ''

        raw_values = raw_values or []
        indent_str = ' ' * (indent * self.indent_size)
        formatted_props = []

        for key, value in properties.items():
            if value is None:
                continue

            if key in raw_values:
                # Don't quote these values
                formatted_props.append(f"{indent_str}{key}: {value}")
            elif isinstance(value, list):
                # Handle lists
                if value:
                    list_items = ',\n'.join([f"{indent_str}  {item}" for item in value])
                    formatted_props.append(f"{indent_str}{key}: [\n{list_items}\n{indent_str}]")
            elif isinstance(value, dict):
                # Handle nested objects
                nested_props = self._format_properties(value, indent + 1)
                formatted_props.append(f"{indent_str}{key}: {{\n{nested_props}\n{indent_str}}}")
            elif isinstance(value, str) and (value.startswith('Color(') or
                                             value.startswith('Colors.') or
                                             value.startswith('Icons.') or
                                             value.startswith('EdgeInsets.') or
                                             value.startswith('Alignment.') or
                                             value.startswith('TextStyle(') or
                                             value.startswith('BoxDecoration(') or
                                             value.startswith('()') or  # Functions
                                             value in ['true', 'false']):  # Booleans
                # Don't quote Flutter constants and objects
                formatted_props.append(f"{indent_str}{key}: {value}")
            elif isinstance(value, (int, float)):
                formatted_props.append(f"{indent_str}{key}: {value}")
            else:
                formatted_props.append(f"{indent_str}{key}: {value}")

        return ',\n'.join(formatted_props)

    def _to_pascal_case(self, text: str) -> str:
        """Convert text to PascalCase"""
        words = text.replace('-', ' ').replace('_', ' ').split()
        return ''.join(word.capitalize() for word in words)

    def generate_widget_preview(self, component: DynamicPageComponent) -> str:
        """Generate a preview of the widget code for admin display"""
        try:
            code = self.generate_widget(component, indent=0)
            # Limit preview length
            if len(code) > 500:
                code = code[:497] + '...'
            return code
        except Exception as e:
            return f"// Error generating preview: {str(e)}"


class PropertyValueFormatter:
    """
    Formats property values for Flutter code generation
    """

    @staticmethod
    def format_color(value: str) -> str:
        """Format color value for Flutter"""
        if not value:
            return None

        if value.startswith('#'):
            # Hex color
            hex_value = value[1:].upper()
            return f"Color(0xFF{hex_value})"
        elif value.startswith('0x'):
            # Already formatted
            return f"Color({value})"
        elif value.startswith('Colors.'):
            return value
        else:
            # Assume it's a material color name
            return f"Colors.{value}"

    @staticmethod
    def format_edge_insets(value: Any) -> str:
        """Format EdgeInsets value for Flutter"""
        if isinstance(value, str):
            if value.startswith('EdgeInsets.'):
                return value

            # Try to parse simple number for all
            try:
                num = float(value)
                return f"EdgeInsets.all({num})"
            except:
                return "EdgeInsets.all(0)"

        elif isinstance(value, dict):
            if 'all' in value:
                return f"EdgeInsets.all({value['all']})"
            elif 'horizontal' in value or 'vertical' in value:
                h = value.get('horizontal', 0)
                v = value.get('vertical', 0)
                return f"EdgeInsets.symmetric(horizontal: {h}, vertical: {v})"
            else:
                l = value.get('left', 0)
                t = value.get('top', 0)
                r = value.get('right', 0)
                b = value.get('bottom', 0)
                return f"EdgeInsets.only(left: {l}, top: {t}, right: {r}, bottom: {b})"

        return "EdgeInsets.all(0)"

    @staticmethod
    def format_alignment(value: str) -> str:
        """Format alignment value for Flutter"""
        if not value:
            return "Alignment.center"

        if value.startswith('Alignment.'):
            return value

        # Map common alignment values
        alignment_map = {
            'center': 'Alignment.center',
            'topLeft': 'Alignment.topLeft',
            'topCenter': 'Alignment.topCenter',
            'topRight': 'Alignment.topRight',
            'centerLeft': 'Alignment.centerLeft',
            'centerRight': 'Alignment.centerRight',
            'bottomLeft': 'Alignment.bottomLeft',
            'bottomCenter': 'Alignment.bottomCenter',
            'bottomRight': 'Alignment.bottomRight',
        }

        return alignment_map.get(value, 'Alignment.center')