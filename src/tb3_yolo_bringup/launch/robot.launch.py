#!/usr/bin/env python3
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.actions import PushRosNamespace
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():

    ld = LaunchDescription()

    # Paths ==========================================================
    pkg_turtlebot3_bringup = FindPackageShare("turtlebot3_bringup")
    pkg_rplidar_ros = FindPackageShare("rplidar_ros")

    # Launch Arguments / Configs ==========================================================
    tb3_param_dir = LaunchConfiguration(
        'tb3_param_dir',
        default=PathJoinSubstitution([
                pkg_turtlebot3_bringup,
                'param',
                'burger.yaml'
            ])
    )
    arg_tb3_param_dir = DeclareLaunchArgument(
        'tb3_param_dir',
        default_value=tb3_param_dir,
        description='Full path to turtlebot3 parameter file to load'
    )
    ld.add_action(arg_tb3_param_dir)

    use_sim_time = LaunchConfiguration('use_sim_time', default='false')
    arg_sim_time = DeclareLaunchArgument(
        'use_sim_time',
        default_value=use_sim_time,
        description='Use simulation (Gazebo) clock if true'
    )
    ld.add_action(arg_sim_time)

    namespace = LaunchConfiguration('namespace', default='')
    arg_namespace = DeclareLaunchArgument(
        'namespace',
        default_value=namespace,
        description='Namespace for nodes'
    )
    ld.add_action(arg_namespace)

    usb_port = LaunchConfiguration('usb_port', default='/dev/ttyACM0')
    arg_usb_port = DeclareLaunchArgument(
        'usb_port',
        default_value=usb_port,
        description='Connected USB port with OpenCR'
    )
    ld.add_action(arg_usb_port)

    # push the namespace to all
    ld.add_action(PushRosNamespace(namespace))

    # Launch =================================
    launch_state_publisher = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            PathJoinSubstitution([
                pkg_turtlebot3_bringup,
                'launch',
                'turtlebot3_state_publisher.launch.py'
            ])
        ),
        launch_arguments={
            'use_sim_time': use_sim_time,
            'namespace': namespace,
        }.items(),
    )
    ld.add_action(launch_state_publisher)

    launch_lidar = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            PathJoinSubstitution([
                pkg_rplidar_ros,
                'launch',
                'rplidar_c1_launch.py'
            ])
        ),
        launch_arguments={
                'port': '/dev/ttyUSB0',
                'frame_id': 'base_scan',
                'namespace': namespace,
            }.items(),
    )
    ld.add_action(launch_lidar)

    # Nodes ================================================
    node_turtlebot3 = Node(
        package='turtlebot3_node',
        executable='turtlebot3_ros',
        parameters=[
            tb3_param_dir,
            {'namespace': namespace}],
        arguments=['-i', usb_port],
        output='screen'
    )
    ld.add_action(node_turtlebot3)

    node_camera_ros = Node(
        package='camera_ros',
        executable='camera_node',
        parameters=[{
            'width': 400, 
            'height': 225, 
            'format': 'BGR888', 
            'sensor_mode': '2304:1296', 
            'FrameDurationLimits': '[33333,33333]'
        }],
        output='screen',
    )
    ld.add_action(node_camera_ros)

    
    node_watchdog = Node(
        package='tb3_yolo_bringup',
        executable='tb3_yolo_watchdog',
        parameters=[{
            'period': 0.5,
        }],
        output='screen',
    )
    ld.add_action(node_watchdog)

    return ld