"""GPU-only MoveIt server; bring up the robot/controllers separately."""
from pathlib import Path
import yaml
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, OpaqueFunction
from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from moveit_configs_utils import MoveItConfigsBuilder


def setup(context):
    package = LaunchConfiguration('config_package').perform(context)
    config = MoveItConfigsBuilder('smart', package_name=package).to_moveit_configs()
    share = Path(get_package_share_directory('smart_cumotion'))
    pipeline = yaml.safe_load((share/'config/cumotion_planning.yaml').read_text())
    config.planning_pipelines = {
        'planning_pipelines': ['cumotion'],
        'default_planning_pipeline': 'cumotion',
        'cumotion': pipeline,
    }
    config.robot_description_kinematics = {'robot_description_kinematics': {
        group: {'kinematics_solver': 'smart_cumotion/Kinematics',
                'kinematics_solver_timeout': 2.0}
        for group in ('left_arm', 'right_arm')
    }}
    params = config.to_dict()
    # Sensor updates are supplied by the robot's existing planning scene setup.
    params.update({'publish_robot_description': True,
                   'publish_robot_description_semantic': True,
                   'publish_planning_scene': True,
                   'publish_geometry_updates': True,
                   'publish_state_updates': True,
                   'publish_transforms_updates': True})
    return [
        Node(package='moveit_ros_move_group', executable='move_group',
             output='screen', parameters=[params]),
        Node(package='rviz2', executable='rviz2', output='screen',
             arguments=['-d', str(config.package_path/'config/moveit.rviz')],
             parameters=[params], condition=IfCondition(LaunchConfiguration('use_rviz'))),
    ]


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument('config_package', default_value='smart_moveit_config',
                              choices=['smart_moveit_config', 'smart_prm_moveit_config', 'smart_star_moveit_config']),
        DeclareLaunchArgument('use_rviz', default_value='false'),
        OpaqueFunction(function=setup),
    ])
