import random

# Mapping hex colors used in the SVG/canvas to player-friendly names
COLOR_NAMES = {
    "#FF746C": "red",
    "#9FDDD0": "mint",
    "#B5DAED": "blue",
    "#FFDC82": "yellow",
    "#A290B7": "purple",
}

COLORS = list(COLOR_NAMES.keys())


def get_rule(difficulty="Easy"):
    """
    Generates a fresh rule dictionary with matching condition values
    and player-friendly prompts every time a round starts.
    """
    hex_color, color_name = random.choice(list(COLOR_NAMES.items()))

    if difficulty == "Easy":
        return random.choice([
            {
                "prompt": f"Choose the {color_name} objects",
                "conditions": [{"attribute": "color", "value": hex_color}],
            },
            {
                "prompt": "Choose the small objects",
                "conditions": [{"attribute": "size", "value": "small"}],
            },
            {
                "prompt": "Choose the big objects",
                "conditions": [{"attribute": "size", "value": "big"}],
            },
        ])

    elif difficulty == "Medium":
        return random.choice([
            {
                "prompt": f"Choose the small {color_name} objects",
                "conditions": [
                    {"attribute": "size", "value": "small"},
                    {"attribute": "color", "value": hex_color},
                ],
            },
            {
                "prompt": f"Choose the big {color_name} objects",
                "conditions": [
                    {"attribute": "size", "value": "big"},
                    {"attribute": "color", "value": hex_color},
                ],
            },
            {
                "prompt": "Choose the big objects with even numbers",
                "conditions": [
                    {"attribute": "size", "value": "big"},
                    {"attribute": "number", "operator": "even"},
                ],
            },
            {
                "prompt": "Choose the small objects with even numbers",
                "conditions": [
                    {"attribute": "size", "value": "small"},
                    {"attribute": "number", "operator": "even"},
                ],
            },
            {
                "prompt": "Choose the big objects with odd numbers",
                "conditions": [
                    {"attribute": "size", "value": "big"},
                    {"attribute": "number", "operator": "odd"}
                ]
            },
            {
                "prompt": "Choose the small objects with odd numbers",
                "conditions": [
                    {"attribute": "size", "value": "small"},
                    {"attribute": "number", "operator": "odd"}
                ]
            }
        ])

    elif difficulty == "Hard":
        return random.choice([
            {
                "prompt": f"Choose the big {color_name} objects with even numbers",
                "conditions": [
                    {"attribute": "size", "value": "big"},
                    {"attribute": "color", "value": hex_color},
                    {"attribute": "number", "operator": "even"},
                ],
            },
            {
                "prompt": f"Choose the small {color_name} objects with even numbers",
                "conditions": [
                    {"attribute": "size", "value": "small"},
                    {"attribute": "color", "value": hex_color},
                    {"attribute": "number", "operator": "even"},
                ],
            }
        ])

    return None