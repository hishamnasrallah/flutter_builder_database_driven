// properties_system/static/properties_system/js/dynamic_properties.js

(function($) {
    'use strict';

    // Initialize when document is ready
    $(document).ready(function() {
        initializeDynamicProperties();
        initializeIconPicker();
        initializeEdgeInsetsWidget();
        initializeAlignmentPicker();
        initializeColorPicker();
        initializePropertyFiltering();
        initializeTemplateSystem();
        initializeCodeEditor();
    });

    /**
     * Initialize dynamic property fields based on widget type
     */
    function initializeDynamicProperties() {
        const $widgetTypeSelect = $('#id_widget_type');

        if ($widgetTypeSelect.length) {
            // Load properties on widget type change
            $widgetTypeSelect.on('change', function() {
                const widgetTypeId = $(this).val();
                if (widgetTypeId) {
                    loadPropertiesForWidget(widgetTypeId);
                }
            });

            // Load initial properties if widget type is selected
            if ($widgetTypeSelect.val()) {
                loadPropertiesForWidget($widgetTypeSelect.val());
            }
        }

        // Handle inline property forms
        $('.inline-group').on('added', function(event, $row) {
            initializePropertyRow($row);
        });
    }

    /**
     * Load and display properties for selected widget type
     */
    function loadPropertiesForWidget(widgetTypeId) {
        $.ajax({
            url: '/api/widget-properties/' + widgetTypeId + '/',
            method: 'GET',
            success: function(data) {
                updatePropertyInlines(data.properties);
                showRelevantPropertyFields(data.widget_type);
            },
            error: function(xhr, status, error) {
                console.error('Failed to load widget properties:', error);
            }
        });
    }

    /**
     * Update property inline forms based on widget type
     */
    function updatePropertyInlines(properties) {
        const $propertyInlines = $('.dynamic_property_instances');

        properties.forEach(function(property) {
            // Check if property already exists
            let $existingRow = $propertyInlines.find(
                'select[name$="-property"] option[value="' + property.id + '"]'
            ).closest('.inline-related');

            if (!$existingRow.length) {
                // Add new property row if it doesn't exist
                addPropertyRow(property);
            } else {
                // Update existing row
                updatePropertyRow($existingRow, property);
            }
        });

        // Hide properties not relevant to this widget type
        $propertyInlines.find('.inline-related').each(function() {
            const $row = $(this);
            const propertyId = $row.find('select[name$="-property"]').val();

            if (propertyId && !properties.find(p => p.id == propertyId)) {
                $row.addClass('hidden-property');
            } else {
                $row.removeClass('hidden-property');
            }
        });
    }

    /**
     * Initialize property row with appropriate widget
     */
    function initializePropertyRow($row) {
        const $propertySelect = $row.find('select[name$="-property"]');

        $propertySelect.on('change', function() {
            const propertyId = $(this).val();
            if (propertyId) {
                loadPropertyWidget($row, propertyId);
            }
        });

        // Initialize if property is already selected
        if ($propertySelect.val()) {
            loadPropertyWidget($row, $propertySelect.val());
        }
    }

    /**
     * Load appropriate widget for property type
     */
    function loadPropertyWidget($row, propertyId) {
        $.ajax({
            url: '/api/property-details/' + propertyId + '/',
            method: 'GET',
            success: function(data) {
                updatePropertyValueField($row, data);
            }
        });
    }

    /**
     * Update property value field based on property type
     */
    function updatePropertyValueField($row, propertyData) {
        const propertyType = propertyData.property_type;
        const $valueContainer = $row.find('.property-value-container');

        // Hide all value fields
        $row.find('[name$="-value_string"], [name$="-value_integer"], ' +
                  '[name$="-value_float"], [name$="-value_boolean"], ' +
                  '[name$="-value_color"]').closest('.field-box').hide();

        // Show relevant field based on property type
        switch(propertyType) {
            case 'string':
            case 'enum':
            case 'icon':
            case 'function':
                $row.find('[name$="-value_string"]').closest('.field-box').show();
                break;
            case 'integer':
                $row.find('[name$="-value_integer"]').closest('.field-box').show();
                break;
            case 'float':
                $row.find('[name$="-value_float"]').closest('.field-box').show();
                break;
            case 'boolean':
                $row.find('[name$="-value_boolean"]').closest('.field-box').show();
                break;
            case 'color':
                $row.find('[name$="-value_color"]').closest('.field-box').show();
                break;
            case 'related_component':
                $row.find('[name$="-value_related_component"]').closest('.field-box').show();
                break;
            case 'related_components_list':
                $row.find('[name$="-value_related_components_list"]').closest('.field-box').show();
                break;
        }

        // Add help text
        if (propertyData.description) {
            $row.find('.help').text(propertyData.description);
        }

        // Add validation
        if (propertyData.is_required) {
            $row.find('input, select, textarea').prop('required', true);
        }
    }

    /**
     * Icon Picker Widget
     */
    function initializeIconPicker() {
        $(document).on('click', '.icon-picker-input', function() {
            const $input = $(this);
            const $dropdown = $input.siblings('.icon-picker-dropdown');

            $dropdown.toggle();
        });

        $(document).on('click', '.icon-option', function() {
            const $option = $(this);
            const iconName = $option.data('icon');
            const $widget = $option.closest('.icon-picker-widget');
            const $input = $widget.find('.icon-picker-input');
            const $preview = $widget.find('.icon-preview i');

            $input.val(iconName);
            $preview.text(iconName);
            $widget.find('.icon-picker-dropdown').hide();
        });

        // Search functionality
        $(document).on('input', '.icon-search', function() {
            const searchTerm = $(this).val().toLowerCase();
            const $widget = $(this).closest('.icon-picker-widget');

            $widget.find('.icon-option').each(function() {
                const iconName = $(this).data('icon').toLowerCase();
                $(this).toggle(iconName.includes(searchTerm));
            });
        });
    }

    /**
     * EdgeInsets Widget
     */
    function initializeEdgeInsetsWidget() {
        $(document).on('change', 'input[name$="_mode"]', function() {
            const $widget = $(this).closest('.edge-insets-widget');
            const mode = $(this).val();
            const name = $widget.data('name');

            // Hide all modes
            $widget.find('.edge-insets-all, .edge-insets-symmetric, .edge-insets-individual').hide();

            // Show selected mode
            $widget.find('.edge-insets-' + mode).show();

            updateEdgeInsetsValue($widget);
        });

        $(document).on('input', '.ei-all, .ei-horizontal, .ei-vertical, ' +
                                '.ei-left, .ei-top, .ei-right, .ei-bottom', function() {
            const $widget = $(this).closest('.edge-insets-widget');
            updateEdgeInsetsValue($widget);
        });
    }

    function updateEdgeInsetsValue($widget) {
        const name = $widget.data('name');
        const mode = $widget.find('input[name="' + name + '_mode"]:checked').val();
        let value = '';

        if (mode === 'all') {
            const all = $widget.find('.ei-all').val() || 0;
            value = `EdgeInsets.all(${all})`;
        } else if (mode === 'symmetric') {
            const horizontal = $widget.find('.ei-horizontal').val() || 0;
            const vertical = $widget.find('.ei-vertical').val() || 0;
            value = `EdgeInsets.symmetric(horizontal: ${horizontal}, vertical: ${vertical})`;
        } else if (mode === 'individual') {
            const left = $widget.find('.ei-left').val() || 0;
            const top = $widget.find('.ei-top').val() || 0;
            const right = $widget.find('.ei-right').val() || 0;
            const bottom = $widget.find('.ei-bottom').val() || 0;

            if (left == right && top == bottom && left == top) {
                value = `EdgeInsets.all(${left})`;
            } else if (left == right && top == bottom) {
                value = `EdgeInsets.symmetric(horizontal: ${left}, vertical: ${top})`;
            } else {
                value = `EdgeInsets.only(left: ${left}, top: ${top}, right: ${right}, bottom: ${bottom})`;
            }
        }

        $widget.find('input[name="' + name + '"]').val(value);
        $widget.find('#' + name + '_preview').text(value);
    }

    /**
     * Alignment Picker Widget
     */
    function initializeAlignmentPicker() {
        $(document).on('click', '.alignment-option', function() {
            const $option = $(this);
            const $widget = $option.closest('.alignment-picker-widget');
            const value = $option.data('value');

            // Update selection
            $widget.find('.alignment-option').removeClass('selected');
            $option.addClass('selected');

            // Update value
            $widget.find('input[type="hidden"]').val(value);
            $widget.find('.alignment-label code').text(value);
        });
    }

    /**
     * Color Picker Widget
     */
    function initializeColorPicker() {
        $(document).on('input', '.color-picker', function() {
            const $picker = $(this);
            const $widget = $picker.closest('.color-picker-widget');
            const value = $picker.val();

            $widget.find('.color-input').val(value);
            $widget.find('.color-preview').css('background-color', value);
        });

        $(document).on('input', '.color-input', function() {
            const $input = $(this);
            const $widget = $input.closest('.color-picker-widget');
            const value = $input.val();

            if (/^#[0-9A-Fa-f]{6}$/.test(value)) {
                $widget.find('.color-picker').val(value);
                $widget.find('.color-preview').css('background-color', value);
            }
        });

        $(document).on('click', '.color-chip', function() {
            const $chip = $(this);
            const $widget = $chip.closest('.color-picker-widget');
            const color = $chip.data('color');

            $widget.find('.color-input').val(color);
            $widget.find('.color-picker').val(color);
            $widget.find('.color-preview').css('background-color', color);
        });
    }

    /**
     * Property Filtering
     */
    function initializePropertyFiltering() {
        const $filterContainer = $('<div class="property-filter-container">' +
            '<input type="text" class="property-filter" placeholder="Filter properties...">' +
            '<select class="property-category-filter">' +
            '<option value="">All Categories</option>' +
            '<option value="appearance">Appearance</option>' +
            '<option value="layout">Layout</option>' +
            '<option value="behavior">Behavior</option>' +
            '<option value="content">Content</option>' +
            '</select>' +
            '</div>');

        $('.inline-group .tabular').prepend($filterContainer);

        $(document).on('input', '.property-filter', function() {
            const filterText = $(this).val().toLowerCase();
            const $inlineGroup = $(this).closest('.inline-group');

            $inlineGroup.find('.inline-related').each(function() {
                const $row = $(this);
                const propertyName = $row.find('select[name$="-property"] option:selected').text().toLowerCase();

                if (propertyName.includes(filterText)) {
                    $row.show();
                } else {
                    $row.hide();
                }
            });
        });

        $(document).on('change', '.property-category-filter', function() {
            const category = $(this).val();
            const $inlineGroup = $(this).closest('.inline-group');

            $inlineGroup.find('.inline-related').each(function() {
                const $row = $(this);
                const propertyCategory = $row.data('property-category');

                if (!category || propertyCategory === category) {
                    $row.show();
                } else {
                    $row.hide();
                }
            });
        });
    }

    /**
     * Template System
     */
    function initializeTemplateSystem() {
        // Add template buttons
        const $templateButtons = $('<div class="template-buttons">' +
            '<button type="button" class="save-as-template">Save as Template</button>' +
            '<button type="button" class="load-template">Load Template</button>' +
            '</div>');

        $('.submit-row').before($templateButtons);

        $(document).on('click', '.save-as-template', function() {
            const templateName = prompt('Enter template name:');
            if (templateName) {
                saveComponentAsTemplate(templateName);
            }
        });

        $(document).on('click', '.load-template', function() {
            showTemplateSelector();
        });
    }

    function saveComponentAsTemplate(templateName) {
        const componentData = collectComponentData();

        $.ajax({
            url: '/api/save-template/',
            method: 'POST',
            data: JSON.stringify({
                name: templateName,
                data: componentData
            }),
            contentType: 'application/json',
            headers: {
                'X-CSRFToken': getCookie('csrftoken')
            },
            success: function(response) {
                alert('Template saved successfully!');
            },
            error: function(xhr, status, error) {
                alert('Failed to save template: ' + error);
            }
        });
    }

    function showTemplateSelector() {
        $.ajax({
            url: '/api/templates/',
            method: 'GET',
            success: function(templates) {
                const $modal = $('<div class="template-modal">' +
                    '<div class="template-modal-content">' +
                    '<h2>Select a Template</h2>' +
                    '<div class="template-list"></div>' +
                    '<button class="close-modal">Cancel</button>' +
                    '</div>' +
                    '</div>');

                templates.forEach(function(template) {
                    const $templateItem = $('<div class="template-item">' +
                        '<h3>' + template.name + '</h3>' +
                        '<p>' + template.description + '</p>' +
                        '<button data-template-id="' + template.id + '">Load</button>' +
                        '</div>');

                    $modal.find('.template-list').append($templateItem);
                });

                $('body').append($modal);

                $modal.on('click', '[data-template-id]', function() {
                    const templateId = $(this).data('template-id');
                    loadTemplate(templateId);
                    $modal.remove();
                });

                $modal.on('click', '.close-modal', function() {
                    $modal.remove();
                });
            }
        });
    }

    /**
     * Code Editor
     */
    function initializeCodeEditor() {
        // Add format and validate buttons for code fields
        $('.code-editor').each(function() {
            const $editor = $(this);
            const $container = $editor.parent();

            // Add line numbers
            addLineNumbers($editor);

            // Syntax highlighting
            $editor.on('input', function() {
                highlightSyntax($editor);
            });

            // Initial highlighting
            highlightSyntax($editor);
        });
    }

    function addLineNumbers($editor) {
        const lines = $editor.val().split('\n').length;
        const $lineNumbers = $('<div class="line-numbers"></div>');

        for (let i = 1; i <= lines; i++) {
            $lineNumbers.append('<div>' + i + '</div>');
        }

        $editor.before($lineNumbers);
    }

    function highlightSyntax($editor) {
        // Simple syntax highlighting for Dart
        let code = $editor.val();

        // This would be more complex in production
        code = code.replace(/\b(class|extends|implements|with|void|int|double|String|bool|var|final|const|return|if|else|for|while|switch|case|break|continue|new|this|super)\b/g,
                          '<span class="keyword">$1</span>');
        code = code.replace(/(['"])([^'"]*)\1/g, '<span class="string">$1$2$1</span>');
        code = code.replace(/\/\/.*/g, '<span class="comment">$&</span>');

        // Update preview (if exists)
        const $preview = $editor.siblings('.code-preview');
        if ($preview.length) {
            $preview.html(code);
        }
    }

    /**
     * Utility Functions
     */
    function collectComponentData() {
        // Collect all form data for saving as template
        const data = {
            widget_type: $('#id_widget_type').val(),
            properties: []
        };

        $('.dynamic_property_instances .inline-related').each(function() {
            const $row = $(this);
            if (!$row.hasClass('empty-form')) {
                const propertyData = {
                    property: $row.find('[name$="-property"]').val(),
                    value_string: $row.find('[name$="-value_string"]').val(),
                    value_integer: $row.find('[name$="-value_integer"]').val(),
                    value_float: $row.find('[name$="-value_float"]').val(),
                    value_boolean: $row.find('[name$="-value_boolean"]').is(':checked'),
                    value_color: $row.find('[name$="-value_color"]').val(),
                };
                data.properties.push(propertyData);
            }
        });

        return data;
    }

    function getCookie(name) {
        let cookieValue = null;
        if (document.cookie && document.cookie !== '') {
            const cookies = document.cookie.split(';');
            for (let i = 0; i < cookies.length; i++) {
                const cookie = cookies[i].trim();
                if (cookie.substring(0, name.length + 1) === (name + '=')) {
                    cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                    break;
                }
            }
        }
        return cookieValue;
    }

    // Global functions for inline HTML onclick handlers
    window.formatDartCode = function(fieldName) {
        const $field = $('[name="' + fieldName + '"]');
        // Implement Dart code formatting
        alert('Code formatting would be implemented here');
    };

    window.validateDartCode = function(fieldName) {
        const $field = $('[name="' + fieldName + '"]');
        const code = $field.val();

        // Basic validation
        const openBraces = (code.match(/\{/g) || []).length;
        const closeBraces = (code.match(/\}/g) || []).length;

        if (openBraces !== closeBraces) {
            $('.code-status').text('Unmatched braces').addClass('error');
        } else {
            $('.code-status').text('Valid').addClass('success');
        }
    };

})(django.jQuery || jQuery);