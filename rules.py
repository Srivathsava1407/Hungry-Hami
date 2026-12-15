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

SIZE = random.choice(['small', 'big'])

NUMBER = random.randint(3, 12)

def get_rule(difficulty="Easy"):
    """
    Generates a fresh rule dictionary with matching condition values and player-friendly prompts every time a round starts.
    """
    hex_color, color_name = random.choice(list(COLOR_NAMES.items()))

    if difficulty == "Easy":
        return random.choice([
            {
                "prompt": f"Choose the {color_name} objects",
                "conditions": [{"attribute": "color", "value": hex_color}]
            },
            {
                "prompt": f"Choose the {SIZE} objects",
                "conditions": [{"attribute": "size", "value": SIZE}]
            }
        ])

    elif difficulty == "Medium":
        return random.choice([
            {
                "prompt": f"Choose the {SIZE} {color_name} objects",
                "conditions": [
                    {"attribute": "size", "value": SIZE},
                    {"attribute": "color", "value": hex_color}
                ],
            },
            {
                "prompt": f"Choose the {SIZE} objects with even numbers",
                "conditions": [
                    {"attribute": "size", "value": SIZE},
                    {"attribute": "number", "operator": "even"}
                ],
            },
            {
                "prompt": f"Choose the {SIZE} objects with odd numbers",
                "conditions": [
                    {"attribute": "size", "value": SIZE},
                    {"attribute": "number", "operator": "odd"}
                ]
            }
        ])

    elif difficulty == "Hard":
        return random.choice([
            {
                "prompt": f"Choose the {SIZE} {color_name} objects with even numbers",
                "conditions": [
                    {"attribute": "size", "value": SIZE},
                    {"attribute": "color", "value": hex_color},
                    {"attribute": "number", "operator": "even"}
                ],
            },
            {
                "prompt": f"Choose the {SIZE} {color_name} objects with odd numbers",
                "conditions": [
                    {"attribute": "size", "value": SIZE},
                    {"attribute": "color", "value": hex_color},
                    {"attribute": "number", "operator": "odd"}
                ],
            },
            {
                "prompt": f"Choose the {SIZE} {color_name} objects with multiples of {NUMBER}",
                "conditions": [
                    {"attribute": "size", "value": SIZE},
                    {"attribute": "color", "value": hex_color},
                    {"attribute": "number", "operator": "multiple_of", "value": NUMBER}
                ]
            },
            {
                "prompt": f"Choose the {color_name} objects with prime numbers",
                "conditions": [
                    {"attribute": "color", "value": hex_color},
                    {"attribute": "number", "operator": "prime"}
                ],
            }
        ])

    return None