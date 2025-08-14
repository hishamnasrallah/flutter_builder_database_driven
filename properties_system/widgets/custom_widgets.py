# properties_system/widgets/custom_widgets.py

from django import forms
from django.forms.widgets import Widget
from django.utils.safestring import mark_safe
from django.template.loader import render_to_string
import json


class IconPickerWidget(forms.TextInput):
    """
    Custom widget for selecting Material Icons with visual preview
    """
    template_name = 'widgets/icon_picker.html'

    def __init__(self, attrs=None):
        default_attrs = {
            'class': 'icon-picker-input',
            'placeholder': 'Search for an icon...'
        }
        if attrs:
            default_attrs.update(attrs)
        super().__init__(default_attrs)

    def render(self, name, value, attrs=None, renderer=None):
        """Render the icon picker widget with preview"""
        context = {
            'name': name,
            'value': value or '',
            'attrs': self.build_attrs(attrs),
            'popular_icons': [
                'home', 'search', 'settings', 'person', 'menu', 'close',
                'add', 'delete', 'edit', 'save', 'share', 'favorite',
                'star', 'shopping_cart', 'notifications', 'email',
                'phone', 'calendar_today', 'check', 'arrow_back'
            ]
        }

        html = f'''
        <div class="icon-picker-widget">
            <input type="text" name="{name}" value="{value or ''}" 
                   class="icon-picker-input" placeholder="Search icons..."
                   id="id_{name}">
            <div class="icon-preview">
                <i class="material-icons">{value or 'help_outline'}</i>
            </div>
            <div class="icon-picker-dropdown" style="display: none;">
                <div class="icon-search-box">
                    <input type="text" class="icon-search" placeholder="Search icons...">
                </div>
                <div class="icon-grid">
                    {"".join([f'<div class="icon-option" data-icon="{icon}"><i class="material-icons">{icon}</i><span>{icon}</span></div>' for icon in context['popular_icons']])}
                </div>
            </div>
        </div>
        <link href="https://fonts.googleapis.com/icon?family=Material+Icons" rel="stylesheet">
        <style>
            .icon-picker-widget {{ position: relative; display: inline-flex; align-items: center; }}
            .icon-picker-input {{ padding-right: 40px !important; }}
            .icon-preview {{ position: absolute; right: 10px; pointer-events: none; }}
            .icon-preview i {{ font-size: 24px; color: #666; }}
            .icon-picker-dropdown {{ 
                position: absolute; top: 100%; left: 0; z-index: 1000;
                background: white; border: 1px solid #ddd; border-radius: 4px;
                box-shadow: 0 2px 10px rgba(0,0,0,0.1); padding: 10px;
                max-height: 300px; overflow-y: auto; min-width: 350px;
            }}
            .icon-grid {{ display: grid; grid-template-columns: repeat(5, 1fr); gap: 5px; }}
            .icon-option {{ 
                padding: 8px; text-align: center; cursor: pointer;
                border: 1px solid transparent; border-radius: 4px;
                transition: all 0.2s;
            }}
            .icon-option:hover {{ background: #f0f0f0; border-color: #2196F3; }}
            .icon-option i {{ display: block; font-size: 24px; margin-bottom: 4px; }}
            .icon-option span {{ font-size: 10px; color: #666; }}
            .icon-search-box {{ margin-bottom: 10px; }}
            .icon-search {{ width: 100%; padding: 5px; border: 1px solid #ddd; border-radius: 4px; }}
        </style>
        '''
        return mark_safe(html)


class EdgeInsetsWidget(forms.Widget):
    """
    Custom widget for EdgeInsets with visual controls for all/symmetric/individual values
    """

    def render(self, name, value, attrs=None, renderer=None):
        """Render EdgeInsets editor with multiple input modes"""
        # Parse existing value
        all_value = left = top = right = bottom = 0
        if value:
            if value.startswith('EdgeInsets.all('):
                all_value = value.replace('EdgeInsets.all(', '').replace(')', '')
            elif value.startswith('EdgeInsets.only('):
                # Parse individual values
                parts = value.replace('EdgeInsets.only(', '').replace(')', '').split(',')
                for part in parts:
                    if 'left:' in part:
                        left = part.split(':')[1].strip()
                    elif 'top:' in part:
                        top = part.split(':')[1].strip()
                    elif 'right:' in part:
                        right = part.split(':')[1].strip()
                    elif 'bottom:' in part:
                        bottom = part.split(':')[1].strip()

        html = f'''
        <div class="edge-insets-widget" data-name="{name}">
            <input type="hidden" name="{name}" id="id_{name}" value="{value or ''}">

            <div class="edge-insets-mode">
                <label>
                    <input type="radio" name="{name}_mode" value="all" checked> 
                    All sides
                </label>
                <label>
                    <input type="radio" name="{name}_mode" value="symmetric"> 
                    Symmetric
                </label>
                <label>
                    <input type="radio" name="{name}_mode" value="individual"> 
                    Individual
                </label>
            </div>

            <div class="edge-insets-all" style="display: block;">
                <label>All: <input type="number" class="ei-all" value="{all_value}" min="0" step="1"></label>
            </div>

            <div class="edge-insets-symmetric" style="display: none;">
                <label>Horizontal: <input type="number" class="ei-horizontal" value="0" min="0" step="1"></label>
                <label>Vertical: <input type="number" class="ei-vertical" value="0" min="0" step="1"></label>
            </div>

            <div class="edge-insets-individual" style="display: none;">
                <div class="edge-insets-visual">
                    <div class="ei-box">
                        <input type="number" class="ei-top" placeholder="Top" value="{top}" min="0" step="1">
                        <div class="ei-middle">
                            <input type="number" class="ei-left" placeholder="Left" value="{left}" min="0" step="1">
                            <div class="ei-center">Content</div>
                            <input type="number" class="ei-right" placeholder="Right" value="{right}" min="0" step="1">
                        </div>
                        <input type="number" class="ei-bottom" placeholder="Bottom" value="{bottom}" min="0" step="1">
                    </div>
                </div>
            </div>

            <div class="edge-insets-preview">
                Preview: <code id="{name}_preview">{value or 'EdgeInsets.all(0)'}</code>
            </div>
        </div>

        <style>
            .edge-insets-widget {{ 
                border: 1px solid #ddd; padding: 10px; border-radius: 4px;
                background: #f9f9f9;
            }}
            .edge-insets-mode {{ margin-bottom: 10px; }}
            .edge-insets-mode label {{ margin-right: 15px; }}
            .edge-insets-visual {{ margin: 10px 0; }}
            .ei-box {{ 
                display: flex; flex-direction: column; align-items: center;
                border: 2px dashed #ccc; padding: 10px; border-radius: 4px;
                max-width: 300px; margin: 0 auto;
            }}
            .ei-middle {{ display: flex; align-items: center; width: 100%; }}
            .ei-center {{ 
                flex: 1; text-align: center; padding: 20px;
                background: #e3f2fd; border: 1px solid #90caf9;
                border-radius: 4px; margin: 5px;
            }}
            .edge-insets-widget input[type="number"] {{ 
                width: 60px; padding: 4px; border: 1px solid #ddd;
                border-radius: 3px;
            }}
            .edge-insets-preview {{ 
                margin-top: 10px; padding-top: 10px; border-top: 1px solid #ddd;
            }}
            .edge-insets-preview code {{ 
                background: #f4f4f4; padding: 4px 8px; border-radius: 3px;
            }}
        </style>
        '''
        return mark_safe(html)


class AlignmentPickerWidget(forms.Widget):
    """
    Visual alignment picker widget with 9-point grid
    """

    def render(self, name, value, attrs=None, renderer=None):
        """Render alignment picker grid"""
        alignments = [
            ('topLeft', 'Alignment.topLeft'),
            ('topCenter', 'Alignment.topCenter'),
            ('topRight', 'Alignment.topRight'),
            ('centerLeft', 'Alignment.centerLeft'),
            ('center', 'Alignment.center'),
            ('centerRight', 'Alignment.centerRight'),
            ('bottomLeft', 'Alignment.bottomLeft'),
            ('bottomCenter', 'Alignment.bottomCenter'),
            ('bottomRight', 'Alignment.bottomRight'),
        ]

        current_value = value or 'Alignment.center'

        html = f'''
        <div class="alignment-picker-widget">
            <input type="hidden" name="{name}" id="id_{name}" value="{current_value}">
            <div class="alignment-grid">
        '''

        for align_key, align_value in alignments:
            selected = 'selected' if align_value == current_value else ''
            html += f'''
                <div class="alignment-option {selected}" data-value="{align_value}">
                    <div class="alignment-dot"></div>
                </div>
            '''

        html += f'''
            </div>
            <div class="alignment-label">Selected: <code>{current_value}</code></div>
        </div>

        <style>
            .alignment-picker-widget {{ 
                display: inline-block; padding: 10px;
                border: 1px solid #ddd; border-radius: 4px;
                background: #f9f9f9;
            }}
            .alignment-grid {{ 
                display: grid; grid-template-columns: repeat(3, 40px);
                grid-template-rows: repeat(3, 40px); gap: 5px;
                margin-bottom: 10px;
            }}
            .alignment-option {{ 
                border: 1px solid #ccc; border-radius: 4px;
                display: flex; align-items: center; justify-content: center;
                cursor: pointer; background: white;
                transition: all 0.2s;
            }}
            .alignment-option:hover {{ background: #e3f2fd; border-color: #2196F3; }}
            .alignment-option.selected {{ 
                background: #2196F3; border-color: #1976D2;
            }}
            .alignment-dot {{ 
                width: 8px; height: 8px; border-radius: 50%;
                background: #666;
            }}
            .alignment-option.selected .alignment-dot {{ background: white; }}
            .alignment-label code {{ 
                background: #f4f4f4; padding: 2px 6px; border-radius: 3px;
            }}
        </style>
        '''
        return mark_safe(html)


class EnumSelectWidget(forms.Select):
    """
    Enhanced select widget for enum values with descriptions
    """

    def __init__(self, choices=None, descriptions=None, attrs=None):
        super().__init__(choices=choices, attrs=attrs)
        self.descriptions = descriptions or {}

    def render(self, name, value, attrs=None, renderer=None):
        """Render select with option descriptions"""
        attrs = attrs or {}
        attrs['class'] = attrs.get('class', '') + ' enum-select-widget'

        html = super().render(name, value, attrs, renderer)

        # Add descriptions as data attributes if provided
        if self.descriptions:
            description_script = '<script>var enumDescriptions = ' + json.dumps(self.descriptions) + ';</script>'
            html += mark_safe(description_script)

        return html


class CodeEditorWidget(forms.Textarea):
    """
    Code editor widget with syntax highlighting for Dart code
    """

    def render(self, name, value, attrs=None, renderer=None):
        """Render code editor with syntax highlighting"""
        attrs = attrs or {}
        attrs['class'] = 'code-editor'
        attrs['rows'] = attrs.get('rows', 10)
        attrs['cols'] = attrs.get('cols', 80)
        attrs['data-language'] = 'dart'

        textarea = super().render(name, value, attrs, renderer)

        html = f'''
        <div class="code-editor-widget">
            {textarea}
            <div class="code-editor-toolbar">
                <button type="button" class="format-code-btn" onclick="formatDartCode('{name}')">
                    Format Code
                </button>
                <button type="button" class="validate-code-btn" onclick="validateDartCode('{name}')">
                    Validate
                </button>
                <span class="code-status"></span>
            </div>
        </div>

        <style>
            .code-editor-widget {{ position: relative; }}
            .code-editor {{ 
                font-family: 'Courier New', monospace; font-size: 13px;
                background: #2b2b2b; color: #f8f8f2;
                border: 1px solid #444; border-radius: 4px;
                padding: 10px; line-height: 1.5;
            }}
            .code-editor-toolbar {{ 
                margin-top: 5px; padding: 5px;
                background: #f0f0f0; border-radius: 4px;
            }}
            .code-editor-toolbar button {{ 
                padding: 4px 10px; margin-right: 5px;
                background: #2196F3; color: white;
                border: none; border-radius: 3px; cursor: pointer;
            }}
            .code-editor-toolbar button:hover {{ background: #1976D2; }}
            .code-status {{ margin-left: 10px; font-size: 12px; }}
            .code-status.success {{ color: green; }}
            .code-status.error {{ color: red; }}
        </style>
        '''
        return mark_safe(html)


class ColorPickerWidget(forms.TextInput):
    """
    Enhanced color picker with material design colors palette
    """

    def render(self, name, value, attrs=None, renderer=None):
        """Render color picker with material colors"""
        material_colors = [
            '#F44336', '#E91E63', '#9C27B0', '#673AB7',
            '#3F51B5', '#2196F3', '#03A9F4', '#00BCD4',
            '#009688', '#4CAF50', '#8BC34A', '#CDDC39',
            '#FFEB3B', '#FFC107', '#FF9800', '#FF5722',
            '#795548', '#9E9E9E', '#607D8B', '#000000'
        ]

        html = f'''
        <div class="color-picker-widget">
            <input type="text" name="{name}" id="id_{name}" value="{value or '#000000'}"
                   class="color-input" pattern="^#[0-9A-Fa-f]{{6}}$">
            <input type="color" class="color-picker" value="{value or '#000000'}">
            <div class="color-preview" style="background-color: {value or '#000000'};"></div>
            <div class="material-colors">
                {"".join([f'<div class="color-chip" data-color="{color}" style="background-color: {color};"></div>' for color in material_colors])}
            </div>
        </div>

        <style>
            .color-picker-widget {{ display: inline-flex; align-items: center; gap: 10px; }}
            .color-input {{ width: 100px; padding: 5px; border: 1px solid #ddd; border-radius: 3px; }}
            .color-picker {{ width: 40px; height: 30px; border: 1px solid #ddd; border-radius: 3px; cursor: pointer; }}
            .color-preview {{ width: 30px; height: 30px; border: 1px solid #ddd; border-radius: 3px; }}
            .material-colors {{ 
                display: flex; flex-wrap: wrap; gap: 5px;
                padding: 5px; border: 1px solid #ddd; border-radius: 3px;
                max-width: 200px;
            }}
            .color-chip {{ 
                width: 20px; height: 20px; border-radius: 3px;
                cursor: pointer; border: 1px solid transparent;
            }}
            .color-chip:hover {{ border-color: #333; transform: scale(1.2); }}
        </style>
        '''
        return mark_safe(html)