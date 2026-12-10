{% macro safe_cast(column, data_type) %}
    try_cast(to_varchar({{ column }}) as {{ data_type }})
{% endmacro %}
