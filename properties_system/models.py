# properties_system/models.py

from django.db import models
from django.core.validators import RegexValidator, MinValueValidator, MaxValueValidator
from django.core.exceptions import ValidationError
from django.contrib.auth.models import User
from colorfield.fields import ColorField
import json


class WidgetType(models.Model):
    """
    Represents both UI widgets (Container, Text, Column) and 
    complex Flutter objects (TextStyle, EdgeInsets, BoxDecoration)
    """
    name = models.CharField(
        max_length=100,
        unique=True,
        help_text="Widget name as it appears in Flutter (e.g., 'Container', 'TextStyle')"
    )
    flutter_class = models.CharField(
        max_length=100,
        help_text="The actual Flutter class name"
    )
    flutter_package = models.CharField(
        max_length=200,
        default='flutter/material.dart',
        help_text="Flutter package import path"
    )
    is_ui_widget = models.BooleanField(
        default=True,
        help_text="True for UI widgets (Container, Text), False for property objects (TextStyle, EdgeInsets)"
    )
    is_layout_widget = models.BooleanField(
        default=False,
        help_text="True for widgets that arrange other widgets (Row, Column, Stack)"
    )
    description = models.TextField(
        blank=True,
        help_text="User-friendly description of what this widget does"
    )
    icon = models.CharField(
        max_length=50,
        blank=True,
        help_text="Material icon name for UI representation"
    )
    category = models.CharField(
        max_length=50,
        choices=[
            ('layout', 'Layout'),
            ('text', 'Text & Typography'),
            ('input', 'Input & Forms'),
            ('media', 'Media & Images'),
            ('navigation', 'Navigation'),
            ('feedback', 'Feedback & Indicators'),
            ('style', 'Styling & Decoration'),
            ('utility', 'Utility Objects'),
        ],
        default='layout',
        help_text="Category for organizing widgets in the UI"
    )
    min_children = models.IntegerField(
        default=0,
        validators=[MinValueValidator(0)],
        help_text="Minimum number of children required (for layout widgets)"
    )
    max_children = models.IntegerField(
        null=True,
        blank=True,
        help_text="Maximum number of children allowed (null = unlimited)"
    )
    flutter_version = models.CharField(
        max_length=20,
        default='3.0.0',
        help_text="Minimum Flutter version required"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['category', 'name']
        indexes = [
            models.Index(fields=['is_ui_widget', 'category']),
            models.Index(fields=['name']),
        ]

    def __str__(self):
        return f"{self.name} ({'Widget' if self.is_ui_widget else 'Property Object'})"

    def clean(self):
        if self.is_layout_widget and self.max_children == 0:
            raise ValidationError("Layout widgets must accept at least one child")


class WidgetProperty(models.Model):
    """
    Defines the properties available for each WidgetType
    """
    PROPERTY_TYPES = [
        ('string', 'Text/String'),
        ('integer', 'Integer Number'),
        ('float', 'Decimal Number'),
        ('boolean', 'True/False'),
        ('color', 'Color'),
        ('enum', 'Choice from List'),
        ('icon', 'Icon'),
        ('related_component', 'Another Widget/Component'),
        ('related_components_list', 'List of Widgets/Components'),
        ('edge_insets', 'Spacing (EdgeInsets)'),
        ('size', 'Size (Width/Height)'),
        ('alignment', 'Alignment'),
        ('duration', 'Duration (for animations)'),
        ('curve', 'Animation Curve'),
        ('function', 'Callback Function'),
    ]

    widget_type = models.ForeignKey(
        WidgetType,
        on_delete=models.CASCADE,
        related_name='properties'
    )
    name = models.CharField(
        max_length=100,
        help_text="Property name as it appears in Flutter (e.g., 'color', 'fontSize')"
    )
    property_type = models.CharField(
        max_length=30,
        choices=PROPERTY_TYPES,
        help_text="The data type of this property"
    )
    dart_type = models.CharField(
        max_length=100,
        help_text="The Dart type (e.g., 'Color', 'double', 'TextStyle')"
    )
    is_required = models.BooleanField(
        default=False,
        help_text="Whether this property is required for the widget"
    )
    default_value = models.TextField(
        blank=True,
        null=True,
        help_text="Default value if not specified (as string representation)"
    )
    allowed_values = models.JSONField(
        blank=True,
        null=True,
        help_text="For enum types: list of allowed values"
    )
    related_widget_type = models.ForeignKey(
        WidgetType,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='used_as_property',
        help_text="For related_component type: which WidgetType is expected"
    )
    description = models.TextField(
        blank=True,
        help_text="User-friendly explanation of what this property does"
    )
    example_value = models.TextField(
        blank=True,
        help_text="Example of a valid value for this property"
    )
    validation_regex = models.CharField(
        max_length=500,
        blank=True,
        help_text="Regular expression for validating string values"
    )
    min_value = models.FloatField(
        null=True,
        blank=True,
        help_text="Minimum value for numeric properties"
    )
    max_value = models.FloatField(
        null=True,
        blank=True,
        help_text="Maximum value for numeric properties"
    )
    ui_control = models.CharField(
        max_length=50,
        choices=[
            ('text', 'Text Input'),
            ('number', 'Number Input'),
            ('slider', 'Slider'),
            ('switch', 'Toggle Switch'),
            ('select', 'Dropdown Select'),
            ('color_picker', 'Color Picker'),
            ('icon_picker', 'Icon Picker'),
            ('edge_insets_editor', 'EdgeInsets Editor'),
            ('alignment_picker', 'Alignment Picker'),
            ('widget_selector', 'Widget Selector'),
            ('code_editor', 'Code Editor'),
        ],
        default='text',
        help_text="Which UI control to use in admin"
    )
    category = models.CharField(
        max_length=50,
        choices=[
            ('appearance', 'Appearance'),
            ('layout', 'Layout & Positioning'),
            ('behavior', 'Behavior'),
            ('content', 'Content'),
            ('interaction', 'Interaction'),
            ('animation', 'Animation'),
        ],
        default='appearance',
        help_text="Category for grouping properties in UI"
    )
    sort_order = models.IntegerField(
        default=0,
        help_text="Order in which properties appear in forms"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['widget_type', 'name']
        ordering = ['widget_type', 'category', 'sort_order', 'name']
        indexes = [
            models.Index(fields=['widget_type', 'property_type']),
        ]

    def __str__(self):
        return f"{self.widget_type.name}.{self.name} ({self.get_property_type_display()})"

    def clean(self):
        # Validate enum properties have allowed values
        if self.property_type == 'enum' and not self.allowed_values:
            raise ValidationError("Enum properties must have allowed_values defined")

        # Validate related component properties have related widget type
        if self.property_type in ['related_component', 'related_components_list'] and not self.related_widget_type:
            raise ValidationError("Related component properties must specify related_widget_type")


class DynamicPageComponent(models.Model):
    """
    Represents an instance of a widget in a page
    """
    name = models.CharField(
        max_length=255,
        help_text="Descriptive name for this component instance"
    )
    widget_type = models.ForeignKey(
        WidgetType,
        on_delete=models.PROTECT,
        help_text="The type of widget this component represents"
    )
    parent_component = models.ForeignKey(
        'self',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='child_components',
        help_text="Parent component in the widget tree"
    )
    page = models.ForeignKey(
        'DynamicPage',  # Adjust to your actual Page model
        on_delete=models.CASCADE,
        related_name='components',
        null=True,
        blank=True,
        help_text="The page this component belongs to"
    )
    sort_order = models.IntegerField(
        default=0,
        help_text="Order within parent's children"
    )
    is_template = models.BooleanField(
        default=False,
        help_text="If true, this component can be reused as a template"
    )
    template_name = models.CharField(
        max_length=100,
        blank=True,
        help_text="Name for the template (if is_template=True)"
    )
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # Keep old field for backward compatibility during migration
    properties_json_deprecated = models.JSONField(
        blank=True,
        null=True,
        help_text="DEPRECATED: Use property_instances instead"
    )

    class Meta:
        ordering = ['page', 'sort_order', 'name']
        indexes = [
            models.Index(fields=['page', 'sort_order']),
            models.Index(fields=['parent_component', 'sort_order']),
            models.Index(fields=['is_template']),
        ]

    def __str__(self):
        return f"{self.name} ({self.widget_type.name})"

    def get_property_value(self, property_name):
        """Helper method to get a property value"""
        try:
            instance = self.property_instances.get(property__name=property_name)
            return instance.get_value()
        except DynamicComponentPropertyInstance.DoesNotExist:
            # Try to get default value
            try:
                prop = self.widget_type.properties.get(name=property_name)
                return prop.default_value
            except WidgetProperty.DoesNotExist:
                return None

    def duplicate(self, new_parent=None, new_page=None):
        """Create a copy of this component and all its properties"""
        new_component = DynamicPageComponent.objects.create(
            name=f"{self.name} (Copy)",
            widget_type=self.widget_type,
            parent_component=new_parent or self.parent_component,
            page=new_page or self.page,
            sort_order=self.sort_order,
            is_template=False,
            created_by=self.created_by
        )

        # Copy all property instances
        for prop_instance in self.property_instances.all():
            prop_instance.duplicate(new_component)

        # Recursively copy children
        for child in self.child_components.all():
            child.duplicate(new_parent=new_component, new_page=new_page)

        return new_component


class DynamicComponentPropertyInstance(models.Model):
    """
    Stores the actual value for a specific property of a DynamicPageComponent
    Replaces the JSONField approach with normalized relational storage
    """
    component = models.ForeignKey(
        DynamicPageComponent,
        on_delete=models.CASCADE,
        related_name='property_instances',
        help_text="The component this property value belongs to"
    )
    property = models.ForeignKey(
        WidgetProperty,
        on_delete=models.PROTECT,
        help_text="The property definition"
    )

    # Value fields for different data types
    value_string = models.TextField(
        blank=True,
        null=True,
        help_text="For text, enum values, hex colors, or simple Dart code"
    )
    value_integer = models.IntegerField(
        blank=True,
        null=True,
        help_text="For whole number values"
    )
    value_float = models.FloatField(
        blank=True,
        null=True,
        help_text="For decimal number values"
    )
    value_boolean = models.BooleanField(
        default=False,
        null=True,
        blank=True,
        help_text="For true/false values"
    )
    value_color = ColorField(
        blank=True,
        null=True,
        help_text="For color values (using color picker)"
    )
    value_related_component = models.ForeignKey(
        DynamicPageComponent,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='used_as_property_value',
        help_text="For properties that reference another component (e.g., TextStyle, BoxDecoration)"
    )
    value_related_components_list = models.ManyToManyField(
        DynamicPageComponent,
        blank=True,
        related_name='used_in_list_property',
        help_text="For properties that contain a list of components (e.g., children)"
    )

    # Metadata
    is_expression = models.BooleanField(
        default=False,
        help_text="If true, value_string contains a Dart expression"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['component', 'property']
        ordering = ['component', 'property__sort_order']
        indexes = [
            models.Index(fields=['component', 'property']),
        ]

    def __str__(self):
        value = self.get_value()
        return f"{self.component.name}.{self.property.name} = {value}"

    def get_value(self):
        """Returns the actual value based on the property type"""
        if self.property.property_type == 'string':
            return self.value_string
        elif self.property.property_type == 'integer':
            return self.value_integer
        elif self.property.property_type == 'float':
            return self.value_float
        elif self.property.property_type == 'boolean':
            return self.value_boolean
        elif self.property.property_type == 'color':
            return self.value_color or self.value_string
        elif self.property.property_type == 'related_component':
            return self.value_related_component
        elif self.property.property_type == 'related_components_list':
            return self.value_related_components_list.all()
        else:
            return self.value_string

    def set_value(self, value):
        """Sets the value in the appropriate field based on property type"""
        # Clear all value fields first
        self.value_string = None
        self.value_integer = None
        self.value_float = None
        self.value_boolean = None
        self.value_color = None
        self.value_related_component = None

        if self.property.property_type == 'string' or self.property.property_type == 'enum':
            self.value_string = str(value)
        elif self.property.property_type == 'integer':
            self.value_integer = int(value)
        elif self.property.property_type == 'float':
            self.value_float = float(value)
        elif self.property.property_type == 'boolean':
            self.value_boolean = bool(value)
        elif self.property.property_type == 'color':
            if value.startswith('#'):
                self.value_color = value
            else:
                self.value_string = value
        elif self.property.property_type == 'related_component':
            self.value_related_component = value
        # Note: related_components_list needs to be handled separately with .set() or .add()

    def clean(self):
        """Validate that the value matches the expected property type"""
        super().clean()

        # Count how many value fields are set
        values_set = sum([
            self.value_string is not None,
            self.value_integer is not None,
            self.value_float is not None,
            self.value_boolean is not None,
            self.value_color is not None,
            self.value_related_component is not None,
            self.value_related_components_list.exists() if self.pk else False
        ])

        if values_set == 0 and self.property.is_required:
            raise ValidationError(f"Property {self.property.name} is required")

        if values_set > 1:
            raise ValidationError("Only one value field should be set")

        # Type-specific validation
        if self.property.property_type == 'enum' and self.value_string:
            if self.property.allowed_values and self.value_string not in self.property.allowed_values:
                raise ValidationError(f"Value must be one of: {', '.join(self.property.allowed_values)}")

        if self.property.property_type in ['integer', 'float']:
            value = self.value_integer if self.property.property_type == 'integer' else self.value_float
            if value is not None:
                if self.property.min_value is not None and value < self.property.min_value:
                    raise ValidationError(f"Value must be at least {self.property.min_value}")
                if self.property.max_value is not None and value > self.property.max_value:
                    raise ValidationError(f"Value must be at most {self.property.max_value}")

        if self.property.validation_regex and self.value_string:
            import re
            if not re.match(self.property.validation_regex, self.value_string):
                raise ValidationError(f"Value does not match required format")

    def duplicate(self, new_component):
        """Create a copy of this property instance for a new component"""
        new_instance = DynamicComponentPropertyInstance.objects.create(
            component=new_component,
            property=self.property,
            value_string=self.value_string,
            value_integer=self.value_integer,
            value_float=self.value_float,
            value_boolean=self.value_boolean,
            value_color=self.value_color,
            value_related_component=self.value_related_component,
            is_expression=self.is_expression
        )

        # Handle M2M field separately
        if self.property.property_type == 'related_components_list':
            new_instance.value_related_components_list.set(self.value_related_components_list.all())

        return new_instance


class DynamicPage(models.Model):
    """
    Placeholder for the Page model - adjust according to your actual model
    """
    name = models.CharField(max_length=255)
    slug = models.SlugField(unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name