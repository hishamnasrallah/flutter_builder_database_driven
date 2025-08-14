# properties_system/management/commands/init_sample_data.py

from django.core.management.base import BaseCommand
from django.db import transaction
from properties_system.models import WidgetType, WidgetProperty, DynamicPageComponent, DynamicComponentPropertyInstance, \
    DynamicPage


class Command(BaseCommand):
    """
    Initialize sample widget types and properties for Flutter widgets.
    Usage: python manage.py init_sample_data
    """
    help = 'Initialize sample widget types and properties for the Flutter widget system'

    def add_arguments(self, parser):
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Clear existing data before initialization'
        )
        parser.add_argument(
            '--with-examples',
            action='store_true',
            help='Create example components and pages'
        )

    def handle(self, *args, **options):
        with transaction.atomic():
            if options['clear']:
                self.stdout.write('Clearing existing data...')
                WidgetProperty.objects.all().delete()
                WidgetType.objects.all().delete()
                DynamicComponentPropertyInstance.objects.all().delete()
                DynamicPageComponent.objects.all().delete()
                DynamicPage.objects.all().delete()

            self.stdout.write('Creating widget types...')
            self.create_widget_types()

            self.stdout.write('Creating widget properties...')
            self.create_widget_properties()

            if options['with_examples']:
                self.stdout.write('Creating example components...')
                self.create_example_components()

            self.stdout.write(self.style.SUCCESS('Successfully initialized sample data'))

    def create_widget_types(self):
        """Create common Flutter widget types"""

        # Layout Widgets
        container = WidgetType.objects.create(
            name='Container',
            flutter_class='Container',
            category='layout',
            is_ui_widget=True,
            is_layout_widget=False,
            description='A convenience widget that combines common painting, positioning, and sizing widgets.',
            icon='crop_square',
            max_children=1
        )

        column = WidgetType.objects.create(
            name='Column',
            flutter_class='Column',
            category='layout',
            is_ui_widget=True,
            is_layout_widget=True,
            description='Displays its children in a vertical array.',
            icon='view_agenda'
        )

        row = WidgetType.objects.create(
            name='Row',
            flutter_class='Row',
            category='layout',
            is_ui_widget=True,
            is_layout_widget=True,
            description='Displays its children in a horizontal array.',
            icon='view_column'
        )

        stack = WidgetType.objects.create(
            name='Stack',
            flutter_class='Stack',
            category='layout',
            is_ui_widget=True,
            is_layout_widget=True,
            description='Positions its children relative to the edges of its box.',
            icon='layers'
        )

        center = WidgetType.objects.create(
            name='Center',
            flutter_class='Center',
            category='layout',
            is_ui_widget=True,
            is_layout_widget=False,
            description='Centers its child within itself.',
            icon='filter_center_focus',
            max_children=1
        )

        padding = WidgetType.objects.create(
            name='Padding',
            flutter_class='Padding',
            category='layout',
            is_ui_widget=True,
            is_layout_widget=False,
            description='Adds padding around its child.',
            icon='format_indent_increase',
            max_children=1
        )

        # Text & Typography
        text = WidgetType.objects.create(
            name='Text',
            flutter_class='Text',
            category='text',
            is_ui_widget=True,
            is_layout_widget=False,
            description='Displays a string of text with single style.',
            icon='text_fields'
        )

        # Input Widgets
        text_field = WidgetType.objects.create(
            name='TextField',
            flutter_class='TextField',
            category='input',
            is_ui_widget=True,
            is_layout_widget=False,
            description='A material design text field.',
            icon='edit'
        )

        elevated_button = WidgetType.objects.create(
            name='ElevatedButton',
            flutter_class='ElevatedButton',
            category='input',
            is_ui_widget=True,
            is_layout_widget=False,
            description='A material design elevated button.',
            icon='smart_button',
            max_children=1
        )

        icon_button = WidgetType.objects.create(
            name='IconButton',
            flutter_class='IconButton',
            category='input',
            is_ui_widget=True,
            is_layout_widget=False,
            description='A material design icon button.',
            icon='touch_app'
        )

        # Media Widgets
        icon = WidgetType.objects.create(
            name='Icon',
            flutter_class='Icon',
            category='media',
            is_ui_widget=True,
            is_layout_widget=False,
            description='A material design icon.',
            icon='insert_emoticon'
        )

        image = WidgetType.objects.create(
            name='Image',
            flutter_class='Image',
            category='media',
            is_ui_widget=True,
            is_layout_widget=False,
            description='Displays an image.',
            icon='image'
        )

        # Navigation
        app_bar = WidgetType.objects.create(
            name='AppBar',
            flutter_class='AppBar',
            category='navigation',
            is_ui_widget=True,
            is_layout_widget=False,
            description='A material design app bar.',
            icon='web_asset'
        )

        # Feedback Widgets
        circular_progress = WidgetType.objects.create(
            name='CircularProgressIndicator',
            flutter_class='CircularProgressIndicator',
            category='feedback',
            is_ui_widget=True,
            is_layout_widget=False,
            description='A material design circular progress indicator.',
            icon='refresh'
        )

        # Property Objects (Non-UI)
        text_style = WidgetType.objects.create(
            name='TextStyle',
            flutter_class='TextStyle',
            category='style',
            is_ui_widget=False,
            is_layout_widget=False,
            description='An immutable style describing how to format and paint text.'
        )

        edge_insets = WidgetType.objects.create(
            name='EdgeInsets',
            flutter_class='EdgeInsets',
            category='utility',
            is_ui_widget=False,
            is_layout_widget=False,
            description='An immutable set of offsets in each of the four cardinal directions.'
        )

        box_decoration = WidgetType.objects.create(
            name='BoxDecoration',
            flutter_class='BoxDecoration',
            category='style',
            is_ui_widget=False,
            is_layout_widget=False,
            description='An immutable description of how to paint a box.'
        )

        border_radius = WidgetType.objects.create(
            name='BorderRadius',
            flutter_class='BorderRadius',
            category='style',
            is_ui_widget=False,
            is_layout_widget=False,
            description='An immutable set of radii for each corner of a rectangle.'
        )

        box_shadow = WidgetType.objects.create(
            name='BoxShadow',
            flutter_class='BoxShadow',
            category='style',
            is_ui_widget=False,
            is_layout_widget=False,
            description='A shadow cast by a box.'
        )

        self.stdout.write(f'Created {WidgetType.objects.count()} widget types')

    def create_widget_properties(self):
        """Create properties for each widget type"""

        # Container properties
        container = WidgetType.objects.get(name='Container')
        self.create_property(container, 'width', 'float', 'double?', category='layout',
                             description='Container width in logical pixels')
        self.create_property(container, 'height', 'float', 'double?', category='layout',
                             description='Container height in logical pixels')
        self.create_property(container, 'color', 'color', 'Color?', category='appearance',
                             description='Background color of the container')
        self.create_property(container, 'padding', 'edge_insets', 'EdgeInsetsGeometry?', category='layout',
                             description='Empty space inside the container')
        self.create_property(container, 'margin', 'edge_insets', 'EdgeInsetsGeometry?', category='layout',
                             description='Empty space around the container')
        self.create_property(container, 'alignment', 'alignment', 'AlignmentGeometry?', category='layout',
                             description='Align the child within the container')
        self.create_property(container, 'decoration', 'related_component', 'BoxDecoration?',
                             related_widget=WidgetType.objects.get(name='BoxDecoration'),
                             category='appearance', description='Decoration to paint behind the child')

        # Column properties
        column = WidgetType.objects.get(name='Column')
        self.create_property(column, 'mainAxisAlignment', 'enum', 'MainAxisAlignment',
                             allowed_values=['start', 'end', 'center', 'spaceBetween', 'spaceAround', 'spaceEvenly'],
                             default='start', category='layout',
                             description='How children should be placed along the main axis')
        self.create_property(column, 'crossAxisAlignment', 'enum', 'CrossAxisAlignment',
                             allowed_values=['start', 'end', 'center', 'stretch', 'baseline'],
                             default='center', category='layout',
                             description='How children should be placed along the cross axis')
        self.create_property(column, 'mainAxisSize', 'enum', 'MainAxisSize',
                             allowed_values=['min', 'max'], default='max', category='layout',
                             description='How much space should be occupied in the main axis')

        # Row properties (similar to Column)
        row = WidgetType.objects.get(name='Row')
        self.create_property(row, 'mainAxisAlignment', 'enum', 'MainAxisAlignment',
                             allowed_values=['start', 'end', 'center', 'spaceBetween', 'spaceAround', 'spaceEvenly'],
                             default='start', category='layout')
        self.create_property(row, 'crossAxisAlignment', 'enum', 'CrossAxisAlignment',
                             allowed_values=['start', 'end', 'center', 'stretch', 'baseline'],
                             default='center', category='layout')
        self.create_property(row, 'mainAxisSize', 'enum', 'MainAxisSize',
                             allowed_values=['min', 'max'], default='max', category='layout')

        # Text properties
        text = WidgetType.objects.get(name='Text')
        self.create_property(text, 'data', 'string', 'String', is_required=True,
                             category='content', description='The text to display')
        self.create_property(text, 'style', 'related_component', 'TextStyle?',
                             related_widget=WidgetType.objects.get(name='TextStyle'),
                             category='appearance', description='Style for the text')
        self.create_property(text, 'textAlign', 'enum', 'TextAlign?',
                             allowed_values=['left', 'right', 'center', 'justify', 'start', 'end'],
                             category='layout', description='How the text should be aligned horizontally')
        self.create_property(text, 'overflow', 'enum', 'TextOverflow?',
                             allowed_values=['clip', 'fade', 'ellipsis', 'visible'],
                             category='behavior', description='How visual overflow should be handled')
        self.create_property(text, 'maxLines', 'integer', 'int?', category='layout',
                             description='Maximum number of lines for the text to span')

        # TextStyle properties
        text_style = WidgetType.objects.get(name='TextStyle')
        self.create_property(text_style, 'fontSize', 'float', 'double?', category='appearance',
                             description='The size of glyphs in logical pixels')
        self.create_property(text_style, 'fontWeight', 'enum', 'FontWeight?',
                             allowed_values=['w100', 'w200', 'w300', 'w400', 'w500', 'w600', 'w700', 'w800', 'w900',
                                             'normal', 'bold'],
                             category='appearance', description='The typeface thickness')
        self.create_property(text_style, 'fontStyle', 'enum', 'FontStyle?',
                             allowed_values=['normal', 'italic'],
                             category='appearance', description='The typeface variant')
        self.create_property(text_style, 'color', 'color', 'Color?', category='appearance',
                             description='The color to use when painting the text')
        self.create_property(text_style, 'letterSpacing', 'float', 'double?', category='appearance',
                             description='The amount of space to add between each letter')
        self.create_property(text_style, 'wordSpacing', 'float', 'double?', category='appearance',
                             description='The amount of space to add between each word')
        self.create_property(text_style, 'height', 'float', 'double?', category='appearance',
                             description='The height of this text span, as a multiple of the font size')

        # Icon properties
        icon = WidgetType.objects.get(name='Icon')
        self.create_property(icon, 'icon', 'icon', 'IconData', is_required=True,
                             category='content', description='The icon to display')
        self.create_property(icon, 'size', 'float', 'double?', category='appearance',
                             description='The size of the icon in logical pixels')
        self.create_property(icon, 'color', 'color', 'Color?', category='appearance',
                             description='The color to use when drawing the icon')

        # ElevatedButton properties
        button = WidgetType.objects.get(name='ElevatedButton')
        self.create_property(button, 'onPressed', 'function', 'VoidCallback?',
                             category='interaction', description='Called when the button is tapped')

        # Padding properties
        padding = WidgetType.objects.get(name='Padding')
        self.create_property(padding, 'padding', 'edge_insets', 'EdgeInsetsGeometry',
                             is_required=True, category='layout',
                             description='The amount of space to insert around the child')

        # TextField properties
        text_field = WidgetType.objects.get(name='TextField')
        self.create_property(text_field, 'controller', 'string', 'TextEditingController?',
                             category='behavior', description='Controls the text being edited')
        self.create_property(text_field, 'decoration', 'string', 'InputDecoration?',
                             category='appearance', description='The decoration to show around the text field')
        self.create_property(text_field, 'obscureText', 'boolean', 'bool',
                             default='false', category='behavior',
                             description='Whether to hide the text being edited')
        self.create_property(text_field, 'maxLines', 'integer', 'int?', category='layout',
                             description='The maximum number of lines for the text field')

        # BoxDecoration properties
        box_decoration = WidgetType.objects.get(name='BoxDecoration')
        self.create_property(box_decoration, 'color', 'color', 'Color?', category='appearance',
                             description='The color to fill the background')
        self.create_property(box_decoration, 'borderRadius', 'related_component', 'BorderRadiusGeometry?',
                             related_widget=WidgetType.objects.get(name='BorderRadius'),
                             category='appearance', description='The border radius of the box')
        self.create_property(box_decoration, 'boxShadow', 'related_components_list', 'List<BoxShadow>?',
                             related_widget=WidgetType.objects.get(name='BoxShadow'),
                             category='appearance', description='A list of shadows cast by the box')

        self.stdout.write(f'Created {WidgetProperty.objects.count()} widget properties')

    def create_property(self, widget_type, name, prop_type, dart_type, **kwargs):
        """Helper to create a widget property"""
        return WidgetProperty.objects.create(
            widget_type=widget_type,
            name=name,
            property_type=prop_type,
            dart_type=dart_type,
            is_required=kwargs.get('is_required', False),
            default_value=kwargs.get('default'),
            allowed_values=kwargs.get('allowed_values'),
            related_widget_type=kwargs.get('related_widget'),
            category=kwargs.get('category', 'appearance'),
            description=kwargs.get('description', ''),
            ui_control=self.get_ui_control(prop_type)
        )

    def get_ui_control(self, prop_type):
        """Map property type to UI control"""
        mapping = {
            'string': 'text',
            'integer': 'number',
            'float': 'number',
            'boolean': 'switch',
            'color': 'color_picker',
            'enum': 'select',
            'icon': 'icon_picker',
            'edge_insets': 'edge_insets_editor',
            'alignment': 'alignment_picker',
            'related_component': 'widget_selector',
            'related_components_list': 'widget_selector',
            'function': 'code_editor'
        }
        return mapping.get(prop_type, 'text')

    def create_example_components(self):
        """Create example components and pages"""

        # Create a sample page
        page = DynamicPage.objects.create(
            name='Sample Home Page',
            slug='sample-home'
        )

        # Create a container with styling
        container = DynamicPageComponent.objects.create(
            name='Main Container',
            widget_type=WidgetType.objects.get(name='Container'),
            page=page,
            sort_order=0
        )

        # Add container properties
        self.add_property_value(container, 'width', value_float=350.0)
        self.add_property_value(container, 'height', value_float=500.0)
        self.add_property_value(container, 'color', value_color='#E3F2FD')
        self.add_property_value(container, 'padding', value_string='EdgeInsets.all(16)')

        # Create a column inside container
        column = DynamicPageComponent.objects.create(
            name='Content Column',
            widget_type=WidgetType.objects.get(name='Column'),
            parent_component=container,
            page=page,
            sort_order=0
        )

        self.add_property_value(column, 'mainAxisAlignment', value_string='center')
        self.add_property_value(column, 'crossAxisAlignment', value_string='center')

        # Add a text widget
        text_title = DynamicPageComponent.objects.create(
            name='Title Text',
            widget_type=WidgetType.objects.get(name='Text'),
            parent_component=column,
            page=page,
            sort_order=0
        )

        self.add_property_value(text_title, 'data', value_string='Welcome to Flutter Builder')

        # Create and link a TextStyle
        text_style = DynamicPageComponent.objects.create(
            name='Title Style',
            widget_type=WidgetType.objects.get(name='TextStyle'),
            page=page
        )

        self.add_property_value(text_style, 'fontSize', value_float=24.0)
        self.add_property_value(text_style, 'fontWeight', value_string='bold')
        self.add_property_value(text_style, 'color', value_color='#1976D2')

        # Link the style to the text
        self.add_property_value(text_title, 'style', value_related_component=text_style)

        # Add an icon
        icon = DynamicPageComponent.objects.create(
            name='Welcome Icon',
            widget_type=WidgetType.objects.get(name='Icon'),
            parent_component=column,
            page=page,
            sort_order=1
        )

        self.add_property_value(icon, 'icon', value_string='star')
        self.add_property_value(icon, 'size', value_float=48.0)
        self.add_property_value(icon, 'color', value_color='#FFC107')

        # Add a button
        button = DynamicPageComponent.objects.create(
            name='Get Started Button',
            widget_type=WidgetType.objects.get(name='ElevatedButton'),
            parent_component=column,
            page=page,
            sort_order=2
        )

        self.add_property_value(button, 'onPressed', value_string='() {}')

        # Add button child text
        button_text = DynamicPageComponent.objects.create(
            name='Button Label',
            widget_type=WidgetType.objects.get(name='Text'),
            parent_component=button,
            page=page,
            sort_order=0
        )

        self.add_property_value(button_text, 'data', value_string='Get Started')

        self.stdout.write(
            f'Created example page with {DynamicPageComponent.objects.filter(page=page).count()} components')

    def add_property_value(self, component, property_name, **kwargs):
        """Helper to add a property value to a component"""
        try:
            prop = WidgetProperty.objects.get(
                widget_type=component.widget_type,
                name=property_name
            )

            DynamicComponentPropertyInstance.objects.create(
                component=component,
                property=prop,
                **kwargs
            )
        except WidgetProperty.DoesNotExist:
            self.stdout.write(self.style.WARNING(
                f'Property {property_name} not found for {component.widget_type.name}'
            ))