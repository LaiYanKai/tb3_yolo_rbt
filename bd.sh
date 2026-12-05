#!/bin/bash
WORKSPACE=$( cd -- "$( dirname -- "${BASH_SOURCE[0]}" )" &> /dev/null && pwd )
cd $WORKSPACE

colcon build --symlink-install --cmake-args -DCMAKE_BUILD_TYPE=Release