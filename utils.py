"""Utility helpers for the application."""


def safe_int(value, default=0):
    """Safely convert a value to int, returning default if empty or invalid."""
    if value is None or value == '':
        return default
    try:
        return int(value)
    except (ValueError, TypeError):
        return default


def safe_float(value, default=0.0):
    """Safely convert a value to float, returning default if empty or invalid."""
    if value is None or value == '':
        return default
    try:
        return float(value)
    except (ValueError, TypeError):
        return default


def format_inr(value, decimal_places=2):
    """Format a number in Indian comma style (e.g. 1,00,000.00)."""
    try:
        value = float(value)
    except (ValueError, TypeError):
        return '0'
    is_negative = value < 0
    value = abs(value)

    # Format with decimals first using standard formatting
    if decimal_places > 0:
        formatted_num = f'{value:.{decimal_places}f}'
        int_str, dec_part = formatted_num.split('.')
        dec_part = '.' + dec_part
    else:
        int_str = str(round(value))
        dec_part = ''

    # Apply Indian grouping to the integer part
    if len(int_str) > 3:
        last3 = int_str[-3:]
        rest = int_str[:-3]
        groups = []
        while rest:
            groups.insert(0, rest[-2:])
            rest = rest[:-2]
        result = ','.join(groups) + ',' + last3
    else:
        result = int_str

    return ('-' + result + dec_part) if is_negative else (result + dec_part)
