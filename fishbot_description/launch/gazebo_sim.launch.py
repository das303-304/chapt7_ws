import launch
import launch_ros
from ament_index_python.packages import get_package_share_directory
import os

def generate_launch_description():
    # Get the path to the robot description package
    pkg_fishbot_description = get_package_share_directory('fishbot_description')
    
    # Define the path to the RViz configuration file
    default_xacro_path = os.path.join(pkg_fishbot_description, 'urdf', 'fishbot/fishbot.urdf.xacro')
    # default_rviz_config_path = os.path.join(default_xacro_path, 'config', 'display_model.rviz')
    default_gaze_world_path = os.path.join(pkg_fishbot_description,'world', 'cust_room.world')
    # default_gaze_world_path = 'worlds/empty.world'

    action_declaration = launch.actions.DeclareLaunchArgument(
        name = 'model', default_value = str(default_xacro_path),description = '加载模型路径'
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

    action_launch_gazebo = launch.actions.IncludeLaunchDescription(
        launch.launch_description_sources.PythonLaunchDescriptionSource(
            [get_package_share_directory('gazebo_ros'), '/launch','/gazebo.launch.py']
        ),
        launch_arguments=[('world', default_gaze_world_path), ('verbose', 'true')],
    )

    action_spwan_entity = launch_ros.actions.Node(
        package = 'gazebo_ros',
        executable = 'spawn_entity.py',
        arguments = [
            '-topic', '/robot_description',
            '-entity', 'fishbot',
        ],
    )

    action_load_joint_state_controller = launch.actions.ExecuteProcess(
        cmd='ros2 control load_controller fishbot_joint_state_broadcaster --set-state active'.split(' '),
    )

    action_load_effort_controller = launch.actions.ExecuteProcess(
        cmd='ros2 control load_controller fishbot_effort_controller --set-state active'.split(' '),
        output='screen',
    )

    action_load_diff_drive__controller = launch.actions.ExecuteProcess(
        cmd='ros2 control load_controller fishbot_diff_drive_controller --set-state active'.split(' '),
        output='screen',
    )

    action_delay = launch.actions.TimerAction(
        period=3.0,
        actions=[action_load_joint_state_controller]
    )



    # Create the launch description
    return launch.LaunchDescription([
        action_declaration,
        action_robot_state_publisher,
        action_launch_gazebo,
        action_spwan_entity,
        launch.actions.RegisterEventHandler(
            launch.event_handlers.OnProcessExit(
                target_action=action_spwan_entity,
                on_exit=[action_delay],
            )
        ),
        launch.actions.RegisterEventHandler(
            launch.event_handlers.OnProcessExit(
                target_action=action_load_joint_state_controller,
                on_exit=[action_load_diff_drive__controller],
            )
        ),
    ])