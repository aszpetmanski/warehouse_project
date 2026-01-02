import os
from ament_index_python.packages import get_package_share_directory

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():

    pkg_share = get_package_share_directory('path_planner_server')
    use_sim_time = LaunchConfiguration('use_sim_time')

    rviz_config = os.path.join(pkg_share, 'rviz', 'pathplanning.rviz')

    controller_yaml_path = os.path.join(pkg_share, 'config', 'controller_sim.yaml')
    planner_yaml_path = os.path.join(pkg_share, 'config', 'planner_sim.yaml')
    recoveries_yaml_path = os.path.join(pkg_share, 'config', 'recoveries_sim.yaml')
    bt_navigator_yaml_path = os.path.join(pkg_share, 'config', 'bt_navigator_sim.yaml')

    # Remap Nav2 output velocity to your diffbot controller input
    cmd_vel_remap = [('/cmd_vel', '/diffbot_base_controller/cmd_vel_unstamped')]

    return LaunchDescription([

        DeclareLaunchArgument(
            'use_sim_time',
            default_value='true',
            description='Use simulation clock'
        ),

        Node(
            package='nav2_controller',
            executable='controller_server',
            name='controller_server',
            output='screen',
            parameters=[controller_yaml_path],
            remappings=cmd_vel_remap,
        ),

        Node(
            package='nav2_planner',
            executable='planner_server',
            name='planner_server',
            output='screen',
            parameters=[planner_yaml_path],
        ),

        Node(
            package='nav2_behaviors',
            executable='behavior_server',
            name='behavior_server',
            output='screen',
            parameters=[recoveries_yaml_path],
            remappings=cmd_vel_remap,
        ),

        Node(
            package='nav2_bt_navigator',
            executable='bt_navigator',
            name='bt_navigator',
            output='screen',
            parameters=[bt_navigator_yaml_path],
        ),

        Node(
            package='rviz2',
            executable='rviz2',
            name='rviz2',
            parameters=[{'use_sim_time': use_sim_time}],
            arguments=['-d', rviz_config],
            output='screen'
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
                    'controller_server',
                    'planner_server',
                    'behavior_server',
                    'bt_navigator'
                ]}
            ],
        ),
    ])
