import launch
import launch_ros
from ament_index_python.packages import get_package_share_directory
import os

def generate_launch_description():
    # Get the path to the robot description package
    pkg_fishbot_description = get_package_share_directory('fishbot_description')
    
    # Define the path to the RViz configuration file
    default_urdf_path = os.path.join(pkg_fishbot_description, 'urdf', 'first_robot.urdf')
    default_rviz_config_path = os.path.join(default_urdf_path, 'config', 'display_model.rviz')

    action_declaration = launch.actions.DeclareLaunchArgument(
        name = 'model', default_value = str(default_urdf_path),description = '加载模型路径'
    )
    substitution_command_result = launch.substitutions.Command(['xacro ', launch.substitutions.LaunchConfiguration('model')])
    robot_description_value = launch_ros.parameter_descriptions.ParameterValue(substitution_command_result, value_type = str)

    action_robot_state_publisher = launch_ros.actions.Node(
        package = 'robot_state_publisher',
        executable = 'robot_state_publisher',
        parameters = [
            {'robot_description':robot_description_value}
        ]
    )

    action_joint_state_publisher = launch_ros.actions.Node(
        package = 'joint_state_publisher',
        executable = 'joint_state_publisher',
    )
    
    action_rviz2_node = launch_ros.actions.Node(
        package = 'rviz2',
        executable = 'rviz2',
        arguments = ['-d', default_rviz_config_path],
    )

    # Create the launch description
    return launch.LaunchDescription([
        action_declaration,
        action_robot_state_publisher,
        action_joint_state_publisher,
        action_rviz2_node,

    ])