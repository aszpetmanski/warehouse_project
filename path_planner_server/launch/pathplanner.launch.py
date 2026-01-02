import os
from ament_index_python.packages import get_package_share_directory

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration, PythonExpression, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    pkg_share = get_package_share_directory('path_planner_server')

    # Launch arg 
    use_sim_time_str = LaunchConfiguration('use_sim_time')
    use_sim_time = ParameterValue(use_sim_time_str, value_type=bool)

    # Case-insensitive check 
    is_sim = PythonExpression(["('", use_sim_time_str, "'.lower() == 'true')"])

    # RVIZ config
    rviz_config = os.path.join(pkg_share, 'rviz', 'pathplanning.rviz')

    # Pick YAMLs based on sim/real
    controller_yaml = PythonExpression([
        "'controller_sim.yaml' if ", is_sim, " else 'controller_real.yaml'"
    ])
    planner_yaml = PythonExpression([
        "'planner_sim.yaml' if ", is_sim, " else 'planner_real.yaml'"
    ])
    recoveries_yaml = PythonExpression([
        "'recoveries_sim.yaml' if ", is_sim, " else 'recoveries_real.yaml'"
    ])
    bt_navigator_yaml = PythonExpression([
        "'bt_navigator_sim.yaml' if ", is_sim, " else 'bt_navigator_real.yaml'"
    ])

    controller_yaml_path = PathJoinSubstitution([pkg_share, 'config', controller_yaml])
    planner_yaml_path = PathJoinSubstitution([pkg_share, 'config', planner_yaml])
    recoveries_yaml_path = PathJoinSubstitution([pkg_share, 'config', recoveries_yaml])
    bt_navigator_yaml_path = PathJoinSubstitution([pkg_share, 'config', bt_navigator_yaml])

    # cmd_vel remap depends ONLY on use_sim_time
    SIM_CMD_VEL_TOPIC = '/diffbot_base_controller/cmd_vel_unstamped'
    REAL_CMD_VEL_TOPIC = '/REAL_CMD_VEL_TOPIC_TODO'

    cmd_vel_target = PythonExpression([
        "'", SIM_CMD_VEL_TOPIC, "' if ", is_sim, " else '", REAL_CMD_VEL_TOPIC, "'"
    ])
    cmd_vel_remap = [('/cmd_vel', cmd_vel_target)]

    return LaunchDescription([
        DeclareLaunchArgument(
            'use_sim_time',
            default_value='true',
            description='Use simulation clock (True/False)'
        ),

        Node(
            package='nav2_controller',
            executable='controller_server',
            name='controller_server',
            output='screen',
            parameters=[controller_yaml_path, {'use_sim_time': use_sim_time}],
            remappings=cmd_vel_remap,
        ),

        Node(
            package='nav2_planner',
            executable='planner_server',
            name='planner_server',
            output='screen',
            parameters=[planner_yaml_path, {'use_sim_time': use_sim_time}],
        ),

        Node(
            package='nav2_behaviors',
            executable='behavior_server',
            name='behavior_server',
            output='screen',
            parameters=[recoveries_yaml_path, {'use_sim_time': use_sim_time}],
            remappings=cmd_vel_remap,
        ),

        Node(
            package='nav2_bt_navigator',
            executable='bt_navigator',
            name='bt_navigator',
            output='screen',
            parameters=[bt_navigator_yaml_path, {'use_sim_time': use_sim_time}],
        ),

        Node(
            package='rviz2',
            executable='rviz2',
            name='rviz2',
            output='screen',
            parameters=[{'use_sim_time': use_sim_time}],
            arguments=['-d', rviz_config],
        ),

        Node(
            package='nav2_lifecycle_manager',
            executable='lifecycle_manager',
            name='lifecycle_manager_pathplanner',
            output='screen',
            parameters=[{
                'use_sim_time': use_sim_time,
                'autostart': True,
                'node_names': [
                    'controller_server',
                    'planner_server',
                    'behavior_server',
                    'bt_navigator'
                ]
            }],
        ),
    ])
