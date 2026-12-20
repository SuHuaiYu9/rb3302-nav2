"""Reconstruct the approach-dependent goal offset from section 3.9.

Coordinates are metres in the map frame. This preview never publishes a goal.
"""
import argparse
import math


def offset_goal(x, y, target_x, target_y):
    """Return the shifted target, leaving a coincident goal unchanged."""
    if not all(math.isfinite(v) for v in (x, y, target_x, target_y)):
        raise ValueError("All coordinates must be finite.")
    dx, dy = target_x - x, target_y - y
    if dx == 0 and dy == 0:
        return target_x, target_y
    yaw = math.atan2(dy, dx)
    return target_x + 0.05 * math.cos(yaw), target_y + 0.03 * math.sin(yaw)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--robot", nargs=2, metavar=("X", "Y"), type=float, required=True)
    parser.add_argument("--target", nargs=2, metavar=("X", "Y"), type=float, required=True)
    args = parser.parse_args()
    try:
        x, y = offset_goal(*args.robot, *args.target)
    except ValueError as error:
        parser.error(str(error))
    print(f"Adjusted target in metres: ({x:.4f}, {y:.4f})")
