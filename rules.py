import random

COLORS = ["#FF746C", "#9FDDD0", "#B5DAED", "#FFDC82", "#A290B7"]

random_color = random.choice(COLORS)

EASY_RULES = [
    {
        "prompt": f"Choose the {random_color} objects",
        "conditions": [{"attribute": "color", "value": random_color}],
    },
    {
        "prompt": "Choose the small objects",
        "conditions": [{"attribute": "size", "value": "small"}],
    },
    {
        "prompt": "Choose the big objects",
        "conditions": [{"attribute": "size", "value": "big"}],
    }
]

MEDIUM_RULES = [
    {
        "prompt": f"Choose the small {random_color} objects",
        "conditions": [
            {"attribute": "size", "value": "small"},
            {"attribute": "color", "value": random_color}
        ]
    },
    {
        "prompt": f"Choose the big {random_color} objects",
        "conditions": [
            {"attribute": "size", "value": "big"},
            {"attribute": "color", "value": random_color}
        ]
    }
]

HARD_RULES = [
    {
        "prompt": "Choose the big objects with even numbers",
        "conditions": [
            {"attribute": "size", "value": "big"},
            {"attribute": "number", "operator": "even"}
        ]
    },
    {
        "prompt": "Choose the small objects with even numbers",
        "conditions": [
            {"attribute": "size", "value": "small"},
            {"attribute": "number", "operator": "even"}
        ]
    }
]