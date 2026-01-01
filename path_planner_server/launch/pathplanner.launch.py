import os
from ament_index_python.packages import get_package_share_directory

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration, PythonExpression
from launch_ros.actions import Node


def generate_launch_description():

    pkg_share = get_package_share_directory('path_planner_server')

    use_sim_time = LaunchConfiguration('use_sim_time')

    planner_yaml = PythonExpression([
        "'planner_sim.yaml' if '", use_sim_time,
        "' == 'true' else 'planner_real.yaml'"
    ])

    planner_yaml_path = os.path.join(pkg_share, 'config')

    return LaunchDescription([

        DeclareLaunchArgument(
            'use_sim_time',
            default_value='false',
            description='Use simulation clock'
        ),

        Node(
            package='nav2_controller',
            executable='controller_server',
            name='controller_server',
            output='screen',
            parameters=[
                os.path.join(pkg_share, 'config', 'controller.yaml'),
                {'use_sim_time': use_sim_time}
            ],
        ),

        Node(
            package='nav2_planner',
            executable='planner_server',
            name='planner_server',
            output='screen',
            parameters=[
                PythonExpression([
                    "'", planner_yaml_path, "/'", planner_yaml
                ]),
                {'use_sim_time': use_sim_time}
            ],
        ),

        Node(
            package='nav2_behaviors',
            executable='behavior_server',
            name='recoveries_server',
            output='screen',
            parameters=[
                os.path.join(pkg_share, 'config', 'recovery.yaml'),
                {'use_sim_time': use_sim_time}
            ],
        ),

        Node(
            package='nav2_bt_navigator',
            executable='bt_navigator',
            name='bt_navigator',
            output='screen',
            parameters=[
                os.path.join(pkg_share, 'config', 'bt_navigator.yaml'),
                {'use_sim_time': use_sim_time}
            ],
        ),

        Node(
            package='nav2_lifecycle_manager',
            executable='lifecycle_manager',
            name='lifecycle_manager_pathplanner',
            output='screen',
            parameters=[
                {'use_sim_time': use_sim_time},
                {'autostart': True},
                {'node_names': [
                    'planner_server',
                    'controller_server',
                    'recoveries_server',
                    'bt_navigator'
                ]}
            ],
        ),
    ])
