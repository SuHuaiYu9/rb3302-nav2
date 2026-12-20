"""Offline checks for the reconstruction. Run from the repository root."""
import ast
import json
import math
import re
import unittest
from pathlib import Path
from xml.etree import ElementTree

try:
    from yaml import safe_load
except ImportError:
    from ruamel.yaml import YAML
    safe_load = YAML(typ="safe", pure=True).load

from tools.waypoint import offset_goal

SRC = Path(__file__).resolve().parents[1] / "src"
PLAN = SRC / "planning_astar"
NAV = safe_load((PLAN / "config/nav2_params.yaml").read_text())


class Waypoints(unittest.TestCase):
    def test_axes(self):
        for x, y, dx, dy in [(1, 0, .05, 0), (-1, 0, -.05, 0),
                             (0, 1, 0, .03), (0, -1, 0, -.03)]:
            with self.subTest(target=(x, y)):
                u, v = offset_goal(0, 0, x, y)
                self.assertAlmostEqual(u, x + dx)
                self.assertAlmostEqual(v, y + dy)

    def test_diagonal_from_nonzero_origin(self):
        u, v = offset_goal(2, 3, 5, 7)
        self.assertAlmostEqual(u, 5.03)
        self.assertAlmostEqual(v, 7.024)

    def test_coincident(self):
        self.assertEqual(offset_goal(2, 1, 2, 1), (2, 1))

    def test_invalid(self):
        for x in (math.nan, math.inf, -math.inf):
            with self.assertRaises(ValueError):
                offset_goal(0, 0, x, 1)


class Settings(unittest.TestCase):
    def test_lidar_mapping(self):
        lua = (SRC / "mapping_cartographer/config/cartographer.lua").read_text()
        for field, expected in (("min_range", "0.16"), ("translation_weight", "1.5"),
                                ("use_odometry", "false"), ("use_imu_data", "false")):
            self.assertRegex(lua, rf"(?m)\b{field}\s*=\s*{re.escape(expected)},?\s*$")

    def test_localisation(self):
        amcl = NAV["amcl"]["ros__parameters"]
        self.assertEqual([amcl[f"alpha{i}"] for i in range(1, 6)], [.4, .4, .7, .3, .2])
        self.assertEqual((amcl["update_min_d"], amcl["update_min_a"]), (.02, .05))
        self.assertLessEqual(amcl["min_particles"], amcl["max_particles"])

    def test_costmaps(self):
        for name, dims in [("local_costmap", (.16, .15)), ("global_costmap", (.20, .19))]:
            with self.subTest(costmap=name):
                cm = NAV[name][name]["ros__parameters"]
                scan = cm["obstacle_layer"]["scan"]
                self.assertTrue(scan["marking"] and scan["clearing"])
                self.assertGreater(scan["obstacle_max_range"], scan["raytrace_max_range"])
                self.assertAlmostEqual(scan["obstacle_max_range"] - scan["raytrace_max_range"], .2)
                xs, ys = zip(*json.loads(cm["footprint"]))
                self.assertEqual((max(xs) - min(xs), max(ys) - min(ys)), dims)
                self.assertEqual(cm["inflation_layer"]["inflation_radius"], .35)

    def test_planner_and_controller(self):
        planner = NAV["planner_server"]["ros__parameters"]["GridBased"]
        self.assertEqual(planner["plugin"], "nav2_smac_planner::SmacPlanner2D")
        self.assertEqual(planner["smoother"], {"w_smooth": .3, "w_data": .2})
        ctl = NAV["controller_server"]["ros__parameters"]
        self.assertEqual(ctl["controller_frequency"], 20.)
        self.assertEqual(ctl["goal_checker"]["xy_goal_tolerance"], .04)
        self.assertEqual(ctl["FollowPath"]["desired_linear_vel"], .25)
        self.assertFalse(ctl["FollowPath"]["use_velocity_scaled_lookahead_dist"])
        self.assertEqual(ctl["FollowPath"]["lookahead_dist"], .2)

    def test_package_files(self):
        for manifest in SRC.glob("*/package.xml"):
            self.assertEqual(ElementTree.parse(manifest).findtext("name"), manifest.parent.name)
        for file in SRC.rglob("*.py"):
            ast.parse(file.read_text(), filename=str(file))
        for file in SRC.rglob("*.rviz"):
            self.assertIn("Visualization Manager", safe_load(file.read_text()))

    def test_preview_default(self):
        launch = (PLAN / "launch/planning.launch.py").read_text()
        self.assertIn("default_value='/rb3302/preview_cmd_vel'", launch)
        self.assertNotIn("default_value='/cmd_vel'", launch)
