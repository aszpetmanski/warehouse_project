import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration, PythonExpression, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    loc_share = get_package_share_directory('localization_server')
    map_pkg_share = get_package_share_directory('map_server')

    # Only exposed arg
    map_file_arg = DeclareLaunchArgument(
        'map_file',
        default_value='warehouse_map_sim.yaml',
        description='Map YAML file name (e.g. warehouse_map_sim.yaml / warehouse_map_real.yaml)'
    )
    map_file = LaunchConfiguration('map_file')

    
    is_real = PythonExpression(["('real' in '", map_file, "'.lower())"])

    # use_sim_time becomes False if "real" else True
    use_sim_time_str = PythonExpression(["'false' if ", is_real, " else 'true'"])
    use_sim_time = ParameterValue(use_sim_time_str, value_type=bool)

    # Pick AMCL config based on real/sim
    amcl_yaml = PythonExpression([
        "'amcl_config_real.yaml' if ", is_real, " else 'amcl_config_sim.yaml'"
    ])
    amcl_yaml_path = PathJoinSubstitution([loc_share, 'config', amcl_yaml])

    # Map yaml path from map_file argument
    map_file_path = PathJoinSubstitution([map_pkg_share, 'config', map_file])

    return LaunchDescription([
        map_file_arg,

        Node(
            package='nav2_map_server',
            executable='map_server',
            name='map_server',
            output='screen',
            parameters=[
                {'use_sim_time': use_sim_time},
                {'yaml_filename': map_file_path},
            ],
        ),

        Node(
            package='nav2_amcl',
            executable='amcl',
            name='amcl',
            output='screen',
            parameters=[
                amcl_yaml_path,
                {'use_sim_time': use_sim_time},
            ],
        ),

        Node(
            package='nav2_lifecycle_manager',
            executable='lifecycle_manager',
            name='lifecycle_manager_localization',
            output='screen',
            parameters=[{
                'use_sim_time': use_sim_time,
                'autostart': True,
                'node_names': ['map_server', 'amcl'],
            }],
        ),
    ])
