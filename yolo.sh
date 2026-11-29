#!/bin/bash
WORKSPACE=$( cd -- "$( dirname -- "${BASH_SOURCE[0]}" )" &> /dev/null && pwd )
cd $WORKSPACE

source install/setup.bash

ros2 run tb3_yolo_tasks tb3_yolo_yolo