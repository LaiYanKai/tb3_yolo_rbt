#!/bin/bash
WORKSPACE=$( cd -- "$( dirname -- "${BASH_SOURCE[0]}" )" &> /dev/null && pwd )
cd $WORKSPACE

MAP_DIR=$WORKSPACE/src/tb3_yolo_bringup/maps
cp $MAP_DIR/map_.pgm $MAP_DIR/map.pgm
cp $MAP_DIR/map_.yaml $MAP_DIR/map.yaml

./bd.sh
