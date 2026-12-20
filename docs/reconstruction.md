# Reconstructing the RB3302 navigation stack

The archived workspace matched the course template at commit `d6d40dd`. This repository applies the settings recorded in the Group 10 final report to two student packages. The original drivers, build products, Git history and alternate planner are omitted.

## What the report establishes

| Component | Settings used here | Report |
| --- | --- | --- |
| Cartographer | LiDAR only, 0.16 m minimum range, translation weight 1.5 | §3.3, Appendix B |
| Localisation | Wheel speed and IMU heading/rate in the 50 Hz EKF, AMCL updates after 2 cm or 0.05 rad | §2, §3.5, Appendix A |
| Costmaps | Local footprint 16 × 15 cm, global 20 × 19 cm, 35 cm inflation radius, cost scaling 3.0 | §3.4, Appendix A |
| Obstacle layer | Mark to 3.0 m, clear to 2.8 m | §3.8 |
| SmacPlanner2D | Travel cost multiplier 10.0, smoothing weights 0.3 and 0.2 | §3.4, §3.7 |
| Regulated Pure Pursuit | 20 Hz, 0.25 m/s, 0.2 m lookahead, 0.8 rad rotation threshold | §2, §3.6, §4.2 |
| Goal | 4 cm XY tolerance, directional offsets up to 5 cm in X and 3 cm in Y | §3.9, §4.2 |

**Assumptions.** Both costmaps use the reported inflation and scan ranges. Footprints are centred rectangles with the longer side along X. Verify these dimensions against the physical robot. The template supplies the EKF wiring and scan timestamp normaliser. Mapping excluded wheel odometry. Navigation used it in the EKF.

**Missing calibration.** The graded map, robot-specific IMU transform, landmark coordinates and original goal publisher were unavailable. The map images are illustrations from the report. Supply a calibrated map and sensor transforms for your own setup. The waypoint tool uses the bearing from robot to target and leaves coincident points unchanged. It does not check obstacles or send goals.

## Offline checks

From the repository root, with Python 3 and PyYAML installed, run

```bash
python3 -m unittest discover -s tests -v
python3 tools/waypoint.py --robot 0 0 --target 0.6 0.6
```

The example prints (0.6354, 0.6212) metres. Tests check configuration values, package syntax and offset geometry. They do not test ROS plugin loading, real-time behaviour or clearance.

## ROS 2 Jazzy setup

Use a ROS 2 Jazzy desktop environment with colcon, rosdep, Cartographer ROS, Nav2 and robot_localization. The robot or a replay must supply a valid TF tree from `base_link` to the sensors, a laser scan on `/scan`, raw wheel odometry on `/odom/raw` and IMU data on `/imu_data_ros`. Use a separate ROS domain for offline work.

```bash
source /opt/ros/jazzy/setup.bash
rosdep install --from-paths src --ignore-src -r -y
colcon build --symlink-install
source install/setup.bash
```

**Map once.** Start Cartographer, then provide scan data covering the course.

```bash
ros2 launch mapping_cartographer mapping.launch.py
```

In a second sourced terminal at the repository root, save the map. Stop the mapping launch before starting localisation.

```bash
mkdir -p maps
ros2 run nav2_map_server map_saver_cli -f "$PWD/maps/course"
```

**Inspect navigation.** Start with the motors disconnected. Confirm map alignment, transforms and both footprints before sending a test goal. In RViz, set the initial pose using **2D Pose Estimate**, then choose **2D Goal Pose**.

```bash
ros2 launch planning_astar planning.launch.py map:="$PWD/maps/course.yaml"
```

The reconstructed launch publishes smoothed commands to `/rb3302/preview_cmd_vel` by default. Inspect this topic and `/cmd_vel_nav_raw` in a second terminal. The launch does not include a base driver. A real deployment needs independent validation of the robot geometry, clearance margins, stopping distance and command routing.

## Sources and attribution

- NUS RB3302 Group 10, *Mapping and Navigation on a 4 × 6 Grid*. The diagrams, results and hardware footage document the original team project.
- The supplied `mapping_cartographer` and `planning_astar` course templates credit `ldaowen` as maintainer and declare Apache-2.0. See [LICENSE](../LICENSE). Changes include package metadata, tuning and the launch defaults above. The media are credited to the project team separately.
- Parameter references from Nav2 for [Smac 2D](https://docs.nav2.org/configuration/packages/smac/configuring-smac-2d.html), [Regulated Pure Pursuit](https://docs.nav2.org/configuration/packages/configuring-regulated-pp.html) and the [obstacle layer](https://docs.nav2.org/configuration/packages/costmap-plugins/obstacle.html).
