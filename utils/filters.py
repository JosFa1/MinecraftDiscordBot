"""
Coordinate filtering to prevent coordinate leaks in Discord
"""
import re
from typing import Optional

# Regex patterns for detecting coordinates
COORDINATE_PATTERNS = [
    # Pattern: X: 123, Y: 64, Z: -456
    re.compile(r'[XYZ]:\s*-?\d+,?\s*[XYZ]:\s*-?\d+,?\s*[XYZ]:\s*-?\d+', re.IGNORECASE),
    
    # Pattern: (-123, 64, 456) or [-123, 64, 456]
    re.compile(r'[\[\(]\s*-?\d+\s*,\s*-?\d+\s*,\s*-?\d+\s*[\]\)]'),
    
    # Pattern: "at -123 64 456"
    re.compile(r'\bat\s+-?\d+\s+-?\d+\s+-?\d+\b'),
    
    # Pattern: "position -123 64 456"
    re.compile(r'\bposition\s+-?\d+\s+-?\d+\s+-?\d+\b', re.IGNORECASE),
    
    # Pattern: three numbers separated by spaces or commas
    re.compile(r'\b-?\d{1,6}\s*,?\s*-?\d{1,3}\s*,?\s*-?\d{1,6}\b'),
]


def filter_coordinates(text: str) -> str:
    """
    Remove coordinates from text to prevent leaks
    
    Args:
        text: The text to filter
    
    Returns:
        The filtered text with coordinates replaced
    """
    filtered = text
    
    for pattern in COORDINATE_PATTERNS:
        filtered = pattern.sub('[coordinates hidden]', filtered)
    
    return filtered


def has_coordinates(text: str) -> bool:
    """
    Check if text contains coordinates
    
    Args:
        text: The text to check
    
    Returns:
        True if coordinates are detected
    """
    for pattern in COORDINATE_PATTERNS:
        if pattern.search(text):
            return True
    return False


def get_world_name_from_dimension(dimension: str) -> str:
    """
    Convert dimension string to friendly world name
    
    Args:
        dimension: Dimension identifier (e.g., "minecraft:overworld")
    
    Returns:
        Friendly world name
    """
    dimension_map = {
        'minecraft:overworld': 'Overworld',
        'minecraft:the_nether': 'Nether',
        'minecraft:the_end': 'End',
        'overworld': 'Overworld',
        'the_nether': 'Nether',
        'nether': 'Nether',
        'the_end': 'End',
        'end': 'End',
    }
    
    return dimension_map.get(dimension.lower(), dimension)


def get_rough_location(x: int, z: int) -> str:
    """
    Convert coordinates to rough location description
    
    Args:
        x: X coordinate
        z: Z coordinate
    
    Returns:
        Rough location description (e.g., "Near spawn", "Far base")
    """
    distance = (x**2 + z**2) ** 0.5
    
    if distance < 500:
        return "Near spawn"
    elif distance < 2000:
        return "Medium distance from spawn"
    elif distance < 5000:
        return "Far from spawn"
    else:
        return "Very far from spawn"


def safe_player_info(info: dict) -> dict:
    """
    Remove coordinate information from player info dictionary
    
    Args:
        info: Player info dictionary
    
    Returns:
        Safe player info without coordinates
    """
    safe_info = info.copy()
    
    # Remove coordinate fields
    for key in ['x', 'y', 'z', 'position', 'location', 'coordinates']:
        safe_info.pop(key, None)
    
    # Replace dimension with world name
    if 'dimension' in safe_info:
        safe_info['world'] = get_world_name_from_dimension(safe_info['dimension'])
        del safe_info['dimension']
    
    return safe_info
