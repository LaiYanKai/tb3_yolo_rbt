import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import SetEnvironmentVariable, DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.substitutions import FindPackageShare
from launch_ros.actions import Node


def generate_launch_description():

    ld = LaunchDescription()

    # Paths ==========================================================
    pkg_tb3_yolo_bringup = FindPackageShare("tb3_yolo_bringup")

    # Launch Arguments / Configs ==========================================================
    map_yaml_file = LaunchConfiguration('map',
        default=PathJoinSubstitution([
            pkg_tb3_yolo_bringup,
            'maps',
            'map.yaml'
        ])
    )
    arg_map = DeclareLaunchArgument(
            'map',
            default_value=map_yaml_file,
            description='Full path to map file to load')
    ld.add_action(arg_map)

    params_file = LaunchConfiguration('params_file',
        default=PathJoinSubstitution([
            pkg_tb3_yolo_bringup,
            'params',
            'run.yaml'
        ])
    )
    arg_params_file = DeclareLaunchArgument(
            'params_file',
            default_value=params_file,
            description='Full path to map file to load')
    ld.add_action(arg_params_file)

    env_stdout_linebuf = SetEnvironmentVariable(
        'RCUTILS_LOGGING_BUFFERED_STREAM', '1'
    )
    ld.add_action(env_stdout_linebuf)

    autostart = LaunchConfiguration('autostart')
    arg_autostart = DeclareLaunchArgument(
        'autostart',
        default_value='true',
        description='Automatically startup the nav2 stack',
    )
    ld.add_action(arg_autostart)

    use_respawn = LaunchConfiguration('use_respawn')
    arg_use_respawn = DeclareLaunchArgument(
        'use_respawn',
        default_value='False',
        description='Whether to respawn if a node crashes. Applied when composition is disabled.',
    )
    ld.add_action(arg_use_respawn)

    log_level = LaunchConfiguration('log_level')
    arg_log_level = DeclareLaunchArgument(
        'log_level', default_value='info', description='log level'
    )
    ld.add_action(arg_log_level)

    remappings = [('/tf', 'tf'), ('/tf_static', 'tf_static')]

    node_map_server = Node(
        package='nav2_map_server',
        executable='map_server',
        name='map_server',
        output='screen',
        respawn=use_respawn,
        respawn_delay=2.0,
        parameters=[params_file, {'yaml_filename': map_yaml_file}],
        arguments=['--ros-args', '--log-level', log_level],
        remappings=remappings,
    )
    ld.add_action(node_map_server)

    node_nav2_amcl = Node(
        package='nav2_amcl',
        executable='amcl',
        name='amcl',
        output='screen',
        respawn=use_respawn,
        respawn_delay=2.0,
        parameters=[params_file],
        arguments=['--ros-args', '--log-level', log_level],
        remappings=remappings,
    )
    ld.add_action(node_nav2_amcl)
    
    lifecycle_nodes = ['map_server', 'amcl']
    
    node_nav2_lifecycle_manager = Node(
        package='nav2_lifecycle_manager',
        executable='lifecycle_manager',
        name='lifecycle_manager_localization',
        output='screen',
        arguments=['--ros-args', '--log-level', log_level],
        parameters=[
            {'autostart': autostart, 'node_names': lifecycle_nodes}
            ],
    )
    ld.add_action(node_nav2_lifecycle_manager)

    return ld