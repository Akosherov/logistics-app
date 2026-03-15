def validate_params_count(params, count):
    if len(params) != count:
        raise ValueError(f"Invalid number of arguments. Expected: {count}; received: {len(params)}.")


def try_parse_float(s):
    try:
        return float(s)
    except ValueError:
        raise ValueError("Invalid value for kg. Should be a number.")


def try_parse_int(s):
    try:
        return int(s)
    except ValueError:
        raise ValueError("Invalid value for ID. Should be an integer.")
