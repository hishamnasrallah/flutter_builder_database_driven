# properties_system/admin.py

from django.contrib import admin
from django import forms
from django.forms import modelform_factory
from django.utils.html import format_html
from django.urls import reverse
from django.utils.safestring import mark_safe
from django.db.models import Count, Q
from django.contrib.admin.widgets import FilteredSelectMultiple
from nested_admin import NestedModelAdmin, NestedTabularInline, NestedStackedInline
from colorfield.widgets import ColorWidget
from django_select2.forms import Select2Widget, Select2MultipleWidget
import json

from .models import (
    WidgetType, WidgetProperty, DynamicPageComponent,
    DynamicComponentPropertyInstance, DynamicPage
)
from .widgets.custom_widgets import (
    IconPickerWidget, EdgeInsetsWidget, AlignmentPickerWidget,
    EnumSelectWidget, CodeEditorWidget
)


# Custom Forms
class DynamicComponentPropertyInstanceForm(forms.ModelForm):
    """Custom form for property instances with dynamic widgets"""

    class Meta:
        model = DynamicComponentPropertyInstance
        fields = '__all__'

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        if self.instance and self.instance.property:
            prop = self.instance.property

            # Hide all value fields initially
            for field_name in ['value_string', 'value_integer', 'value_float',
                               'value_boolean', 'value_color', 'value_related_component',
                               'value_related_components_list']:
                if field_name in self.fields:
                    self.fields[field_name].widget = forms.HiddenInput()

            # Show only the relevant field based on property type
            if prop.property_type == 'string':
                self.fields['value_string'].widget = forms.Textarea(attrs={
                    'rows': 2,
                    'cols': 50,
                    'placeholder': prop.example_value or 'Enter text value'
                })
                self.fields['value_string'].help_text = prop.description

            elif prop.property_type == 'enum':
                choices = [(v, v) for v in (prop.allowed_values or [])]
                self.fields['value_string'].widget = EnumSelectWidget(choices=choices)
                self.fields['value_string'].help_text = prop.description

            elif prop.property_type == 'integer':
                self.fields['value_integer'].widget = forms.NumberInput(attrs={
                    'min': prop.min_value,
                    'max': prop.max_value,
                    'placeholder': prop.example_value or '0'
                })
                self.fields['value_integer'].help_text = prop.description

            elif prop.property_type == 'float':
                self.fields['value_float'].widget = forms.NumberInput(attrs={
                    'min': prop.min_value,
                    'max': prop.max_value,
                    'step': '0.01',
                    'placeholder': prop.example_value or '0.0'
                })
                self.fields['value_float'].help_text = prop.description

            elif prop.property_type == 'boolean':
                self.fields['value_boolean'].widget = forms.CheckboxInput()
                self.fields['value_boolean'].help_text = prop.description

            elif prop.property_type == 'color':
                self.fields['value_color'].widget = ColorWidget()
                self.fields['value_color'].help_text = prop.description

            elif prop.property_type == 'icon':
                self.fields['value_string'].widget = IconPickerWidget()
                self.fields['value_string'].help_text = 'Select an icon'

            elif prop.property_type == 'edge_insets':
                self.fields['value_string'].widget = EdgeInsetsWidget()
                self.fields['value_string'].help_text = 'Set padding/margin values'

            elif prop.property_type == 'alignment':
                self.fields['value_string'].widget = AlignmentPickerWidget()
                self.fields['value_string'].help_text = 'Select alignment'

            elif prop.property_type == 'related_component':
                if prop.related_widget_type:
                    self.fields['value_related_component'].queryset = DynamicPageComponent.objects.filter(
                        widget_type=prop.related_widget_type
                    )
                self.fields['value_related_component'].widget = Select2Widget()
                self.fields['value_related_component'].help_text = prop.description

            elif prop.property_type == 'related_components_list':
                if prop.related_widget_type:
                    self.fields['value_related_components_list'].queryset = DynamicPageComponent.objects.filter(
                        widget_type=prop.related_widget_type
                    )
                self.fields['value_related_components_list'].widget = Select2MultipleWidget()
                self.fields['value_related_components_list'].help_text = prop.description

            elif prop.property_type == 'function':
                self.fields['value_string'].widget = CodeEditorWidget()
                self.fields['value_string'].help_text = 'Enter Dart function code'


class PropertyInstanceInline(NestedTabularInline):
    """Inline admin for property instances"""
    model = DynamicComponentPropertyInstance
    form = DynamicComponentPropertyInstanceForm
    extra = 0
    can_delete = True

    fields = ('property', 'get_value_field', 'is_expression')
    readonly_fields = ('get_value_field',)

    def get_value_field(self, obj):
        """Display the appropriate value field based on property type"""
        if obj.property:
            return format_html(
                '<div class="property-value" data-property-type="{}">{}</div>',
                obj.property.property_type,
                obj.get_value() or 'Not set'
            )
        return '-'

    get_value_field.short_description = 'Value'

    def get_formset(self, request, obj=None, **kwargs):
        formset = super().get_formset(request, obj, **kwargs)

        # If we're editing an existing component, pre-populate with all available properties
        if obj and obj.widget_type:
            # Get all properties for this widget type
            properties = obj.widget_type.properties.all()

            # Set initial data for missing properties
            initial = []
            existing_props = set(obj.property_instances.values_list('property_id', flat=True))

            for prop in properties:
                if prop.id not in existing_props:
                    initial.append({
                        'property': prop,
                        'component': obj,
                    })

            formset.extra = len(initial)
            formset.initial = initial

        return formset


class ChildComponentInline(NestedTabularInline):
    """Inline admin for child components"""
    model = DynamicPageComponent
    fk_name = 'parent_component'
    extra = 0
    fields = ('name', 'widget_type', 'sort_order', 'get_properties_summary')
    readonly_fields = ('get_properties_summary',)

    def get_properties_summary(self, obj):
        """Show a summary of set properties"""
        if obj.pk:
            props = obj.property_instances.select_related('property').all()
            if props:
                items = []
                for prop in props[:5]:  # Show first 5 properties
                    value = prop.get_value()
                    if value:
                        items.append(f"{prop.property.name}: {value}")

                summary = '<br>'.join(items)
                if props.count() > 5:
                    summary += f'<br>... and {props.count() - 5} more'

                return format_html(summary)
        return '-'

    get_properties_summary.short_description = 'Properties'


@admin.register(WidgetType)
class WidgetTypeAdmin(admin.ModelAdmin):
    """Admin for widget types with property management"""
    list_display = ('name', 'flutter_class', 'category', 'is_ui_widget',
                    'is_layout_widget', 'property_count', 'created_at')
    list_filter = ('is_ui_widget', 'is_layout_widget', 'category', 'flutter_package')
    search_fields = ('name', 'flutter_class', 'description')
    readonly_fields = ('created_at', 'updated_at')

    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'flutter_class', 'flutter_package', 'flutter_version')
        }),
        ('Classification', {
            'fields': ('category', 'is_ui_widget', 'is_layout_widget', 'icon')
        }),
        ('Constraints', {
            'fields': ('min_children', 'max_children'),
            'classes': ('collapse',)
        }),
        ('Documentation', {
            'fields': ('description',),
            'classes': ('wide',)
        }),
        ('Metadata', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )

    def property_count(self, obj):
        """Count of properties for this widget type"""
        return obj.properties.count()

    property_count.short_description = 'Properties'

    def get_queryset(self, request):
        return super().get_queryset(request).annotate(
            property_count=Count('properties')
        )


@admin.register(WidgetProperty)
class WidgetPropertyAdmin(admin.ModelAdmin):
    """Admin for widget properties with enhanced filtering"""
    list_display = ('name', 'widget_type', 'property_type', 'dart_type',
                    'is_required', 'category', 'ui_control', 'sort_order')
    list_filter = ('property_type', 'is_required', 'category', 'ui_control', 'widget_type')
    search_fields = ('name', 'dart_type', 'description')
    readonly_fields = ('created_at', 'updated_at')
    list_editable = ('sort_order',)

    fieldsets = (
        ('Basic Information', {
            'fields': ('widget_type', 'name', 'property_type', 'dart_type')
        }),
        ('Configuration', {
            'fields': ('is_required', 'default_value', 'category', 'sort_order', 'ui_control')
        }),
        ('Validation', {
            'fields': ('allowed_values', 'related_widget_type', 'validation_regex',
                       'min_value', 'max_value'),
            'classes': ('collapse',)
        }),
        ('Documentation', {
            'fields': ('description', 'example_value'),
            'classes': ('wide',)
        }),
        ('Metadata', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )

    def formfield_for_dbfield(self, db_field, **kwargs):
        if db_field.name == 'allowed_values':
            kwargs['widget'] = forms.Textarea(attrs={'rows': 3, 'cols': 50})
            kwargs['help_text'] = 'Enter as JSON array, e.g., ["left", "center", "right"]'
        return super().formfield_for_dbfield(db_field, **kwargs)


@admin.register(DynamicPageComponent)
class DynamicPageComponentAdmin(NestedModelAdmin):
    """Enhanced admin for dynamic page components with nested properties"""
    list_display = ('name', 'widget_type', 'page', 'parent_component',
                    'children_count', 'properties_count', 'is_template', 'created_at')
    list_filter = ('widget_type__category', 'widget_type', 'is_template', 'page')
    search_fields = ('name', 'widget_type__name', 'template_name')
    readonly_fields = ('created_at', 'updated_at', 'get_widget_tree', 'get_generated_code_preview')
    inlines = [PropertyInstanceInline, ChildComponentInline]

    fieldsets = (
        ('Component Information', {
            'fields': ('name', 'widget_type', 'page', 'parent_component', 'sort_order')
        }),
        ('Template Settings', {
            'fields': ('is_template', 'template_name'),
            'classes': ('collapse',)
        }),
        ('Widget Tree', {
            'fields': ('get_widget_tree',),
            'classes': ('collapse',)
        }),
        ('Generated Code Preview', {
            'fields': ('get_generated_code_preview',),
            'classes': ('collapse',)
        }),
        ('Metadata', {
            'fields': ('created_by', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )

    def get_widget_tree(self, obj):
        """Display the widget tree structure"""
        if not obj.pk:
            return '-'

        def build_tree(component, level=0):
            indent = '&nbsp;' * (level * 4)
            icon = '📦' if component.widget_type.is_ui_widget else '⚙️'

            html = f'{indent}{icon} <strong>{component.name}</strong> ({component.widget_type.name})<br>'

            for child in component.child_components.all():
                html += build_tree(child, level + 1)

            return html

        return format_html(build_tree(obj))

    get_widget_tree.short_description = 'Widget Tree Structure'

    def get_generated_code_preview(self, obj):
        """Preview of generated Flutter code"""
        if not obj.pk:
            return '-'

        # This would call your generator
        # from generator.relational_widget_generator import RelationalWidgetGenerator
        # code = RelationalWidgetGenerator().generate_widget(obj)

        code = "// Code generation preview will appear here"

        return format_html(
            '<pre style="background: #f4f4f4; padding: 10px; border-radius: 4px; '
            'overflow-x: auto; max-height: 300px;"><code>{}</code></pre>',
            code
        )

    get_generated_code_preview.short_description = 'Generated Flutter Code'

    def children_count(self, obj):
        """Count of child components"""
        return obj.child_components.count()

    children_count.short_description = 'Children'

    def properties_count(self, obj):
        """Count of set properties"""
        return obj.property_instances.count()

    properties_count.short_description = 'Properties'

    def get_queryset(self, request):
        return super().get_queryset(request).select_related(
            'widget_type', 'parent_component', 'page'
        ).prefetch_related(
            'property_instances__property',
            'child_components'
        ).annotate(
            children_count=Count('child_components'),
            properties_count=Count('property_instances')
        )

    def save_model(self, request, obj, form, change):
        if not obj.created_by:
            obj.created_by = request.user
        super().save_model(request, obj, form, change)

    class Media:
        css = {
            'all': ('properties_system/css/admin.css',)
        }
        js = ('properties_system/js/dynamic_properties.js',)


@admin.register(DynamicComponentPropertyInstance)
class DynamicComponentPropertyInstanceAdmin(admin.ModelAdmin):
    """Direct admin for property instances (mainly for debugging)"""
    list_display = ('component', 'property', 'get_value_display', 'is_expression', 'updated_at')
    list_filter = ('property__property_type', 'is_expression', 'property__widget_type')
    search_fields = ('component__name', 'property__name', 'value_string')
    readonly_fields = ('created_at', 'updated_at')

    def get_value_display(self, obj):
        """Display the value with appropriate formatting"""
        value = obj.get_value()

        if obj.property.property_type == 'color' and value:
            return format_html(
                '<span style="background-color: {}; padding: 2px 8px; '
                'border: 1px solid #ccc; border-radius: 3px;">{}</span>',
                value, value
            )
        elif obj.property.property_type == 'boolean':
            if value:
                return format_html('<span style="color: green;">✓ True</span>')
            else:
                return format_html('<span style="color: red;">✗ False</span>')
        elif obj.property.property_type == 'related_component' and value:
            return format_html(
                '<a href="{}">{}</a>',
                reverse('admin:properties_system_dynamicpagecomponent_change', args=[value.pk]),
                value
            )
        elif obj.property.property_type == 'related_components_list':
            if value:
                links = []
                for comp in value[:3]:  # Show first 3
                    links.append(format_html(
                        '<a href="{}">{}</a>',
                        reverse('admin:properties_system_dynamicpagecomponent_change', args=[comp.pk]),
                        comp.name
                    ))

                result = ', '.join(links)
                total = len(value)
                if total > 3:
                    result += f' ... ({total} total)'
                return format_html(result)

        return str(value) if value else '-'

    get_value_display.short_description = 'Value'


@admin.register(DynamicPage)
class DynamicPageAdmin(admin.ModelAdmin):
    """Admin for pages with component management"""
    list_display = ('name', 'slug', 'component_count', 'created_at', 'updated_at')
    search_fields = ('name', 'slug')
    readonly_fields = ('created_at', 'updated_at', 'get_component_tree')
    prepopulated_fields = {'slug': ('name',)}

    def component_count(self, obj):
        """Count of components in this page"""
        return obj.components.count()

    component_count.short_description = 'Components'

    def get_component_tree(self, obj):
        """Display all components in this page as a tree"""
        if not obj.pk:
            return '-'

        root_components = obj.components.filter(parent_component__isnull=True)

        def build_tree(component, level=0):
            indent = '&nbsp;' * (level * 4)
            edit_url = reverse('admin:properties_system_dynamicpagecomponent_change', args=[component.pk])

            html = f'{indent}├─ <a href="{edit_url}">{component.name}</a> ({component.widget_type.name})<br>'

            for child in component.child_components.all():
                html += build_tree(child, level + 1)

            return html

        html = '<div style="font-family: monospace; line-height: 1.5;">'
        for component in root_components:
            html += build_tree(component)
        html += '</div>'

        return format_html(html)

    get_component_tree.short_description = 'Component Tree'

    def get_queryset(self, request):
        return super().get_queryset(request).annotate(
            component_count=Count('components')
        )