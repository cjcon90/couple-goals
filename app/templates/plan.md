{% macro goals(list) %}{% for x in list %}- {{ x.text }} ({{ "done" if x.status == "done" else x.when }}, {{ x.total }} points)
{% if x.promise %}  - {{ (state.me if x.author_id == state.other.id else state.other).name }} promises to: {{ x.promise }}
{% endif %}{% endfor %}{% endmacro %}
# The plan, {{ state.year }}

## Ours

{{ goals(state.ours) }}
## {{ state.me.name }}

{{ goals(state.mine) }}
## {{ state.other.name }}

{{ goals(state.theirs) }}
