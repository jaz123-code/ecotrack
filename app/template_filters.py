def max_key(dictionary):
    """Jinja2 filter to get the key with the maximum value from a dictionary"""
    if not dictionary or not isinstance(dictionary, dict):
        return None
    try:
        return max(dictionary, key=dictionary.get)
    except (ValueError, TypeError):
        return None

def format_kg(value):
    """Format weight in kilograms with proper rounding"""
    if value is None:
        return "N/A"
    try:
        return f"{float(value):.1f} kg"
    except (ValueError, TypeError):
        return "N/A"

def format_percentage(value):
    """Format percentage values"""
    if value is None:
        return "N/A"
    try:
        return f"{float(value):.1f}%"
    except (ValueError, TypeError):
        return "N/A"

def get_item_safe(dictionary, key, default="N/A"):
    """Safely get item from dictionary with default"""
    if not dictionary or not isinstance(dictionary, dict):
        return default
    return dictionary.get(key, default)

def to_json(value):
    """Convert value to JSON string"""
    import json
    return json.dumps(value)

# Register all filters
def register_filters(app):
    app.jinja_env.filters['max_key'] = max_key
    app.jinja_env.filters['format_kg'] = format_kg
    app.jinja_env.filters['format_percentage'] = format_percentage
    app.jinja_env.filters['get_item_safe'] = get_item_safe
    app.jinja_env.filters['to_json'] = to_json