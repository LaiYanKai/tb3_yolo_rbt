#!/bin/bash
WORKSPACE=$( cd -- "$( dirname -- "${BASH_SOURCE[0]}" )" &> /dev/null && pwd )
cd $WORKSPACE

ros2 run nav2_map_server map_saver_cli -f $WORKSPACE/src/tb3_yolo_bringup/maps/map
colcon build --symlink-install