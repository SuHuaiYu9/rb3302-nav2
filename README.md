# ROS 2 navigation in 60 cm corridors

Our skid-steer robot reached **12 of 12 targets without contact** across three graded runs on a 4 × 6 grid at NUS. Two runs included obstacles placed after mapping.

[![A skid-steer robot turns out of a narrow corridor on the physical course](docs/preview.webp)](docs/RB3302_Navigation_Demo.mp4)

[Watch the 32-second hardware demo](docs/RB3302_Navigation_Demo.mp4) · [System diagram](docs/navigation.png) · [Setup and reconstruction notes](docs/reconstruction.md)

> The footage and scores come from the original project. This repository reconstructs the configuration from the team report and course template. The reconstruction has not been tested on hardware.

## What we fixed

**Missing walls.** Cartographer discarded LiDAR returns closer than 30 cm, half the corridor width. We lowered the cutoff to 16 cm and raised the scan matcher's translation weight from 1.0 to 1.5 to limit drift. We also cleaned up the map by hand.

![Initial and final occupancy maps showing clearer outer walls and restored interior partitions](docs/maps.png)

**Disappearing obstacles.** The robot would detour around a box, then turn back. The costmap cleared cells out to 3 m but only marked obstacles within 2.5 m. We extended marking to 3 m and limited clearing to 2.8 m.

## Where accuracy fell short

The robot stopped inside every target square but fully covered only **6 of 12 centre markers**. That cost two points per run, for **42/48** overall. Approaching the same square from different directions exposed errors in the stored target coordinates.

## Explore the code

- [Cartographer](src/mapping_cartographer/config/cartographer.lua) builds the map from LiDAR.
- [Nav2](src/planning_astar/config/nav2_params.yaml) uses AMCL for localisation, Smac 2D A* for planning and Regulated Pure Pursuit for path following.
- [Waypoint calculator](tools/waypoint.py) reproduces the approach-dependent offset without moving a robot.

**NUS RB3302 · Group 10** — Gupta Navya, Su Huaiyu and Zhang Luoxi jointly tested and tuned the system. Huaiyu worked on localisation drift, wheel odometry trials and local costmap tuning.
