# Copyright (c) 2021 PickNik, Inc.
#
# Redistribution and use in source and binary forms, with or without
# modification, are permitted provided that the following conditions are met:
#
#    * Redistributions of source code must retain the above copyright
#      notice, this list of conditions and the following disclaimer.
#
#    * Redistributions in binary form must reproduce the above copyright
#      notice, this list of conditions and the following disclaimer in the
#      documentation and/or other materials provided with the distribution.
#
#    * Neither the name of the {copyright_holder} nor the names of its
#      contributors may be used to endorse or promote products derived from
#      this software without specific prior written permission.
#
# THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS"
# AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE
# IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE
# ARE DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT HOLDER OR CONTRIBUTORS BE
# LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR
# CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF
# SUBSTITUTE GOODS OR SERVICES; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS
# INTERRUPTION) HOWEVER CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN
# CONTRACT, STRICT LIABILITY, OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE)
# ARISING IN ANY WAY OUT OF THE USE OF THIS SOFTWARE, EVEN IF ADVISED OF THE
# POSSIBILITY OF SUCH DAMAGE.
#
# Author: Denis Stogl

import os
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, ExecuteProcess, OpaqueFunction, RegisterEventHandler, SetEnvironmentVariable, TimerAction
from launch.conditions import IfCondition, UnlessCondition
from launch.event_handlers import OnProcessExit
from launch.substitutions import Command, FindExecutable, LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    declared_arguments = []
    # UR specific arguments
    declared_arguments.append(
        DeclareLaunchArgument(
            "ur_type",
            description="Type/series of used UR robot.",
            choices=[
                "ur3",
                "ur5",
                "ur10",
                "ur3e",
                "ur5e",
                "ur7e",
                "ur10e",
                "ur12e",
                "ur16e",
                "ur8long",
                "ur15",
                "ur18",
                "ur20",
                "ur30",
            ],
        )
    )
    declared_arguments.append(
        DeclareLaunchArgument(
            "safety_limits",
            default_value="true",
            description="Enables the safety limits controller if true.",
        )
    )
    declared_arguments.append(
        DeclareLaunchArgument(
            "safety_pos_margin",
            default_value="0.15",
            description="The margin to lower and upper limits in the safety controller.",
        )
    )
    declared_arguments.append(
        DeclareLaunchArgument(
            "safety_k_position",
            default_value="20",
            description="k-position factor in the safety controller.",
        )
    )
    declared_arguments.append(
        DeclareLaunchArgument(
            "description_file",
            default_value=PathJoinSubstitution(
                [FindPackageShare("ur_description"), "urdf", "ur_gazebo.urdf.xacro"]
            ),
            description="URDF/XACRO description file with Gazebo and ros2_control configuration.",
        )
    )
    declared_arguments.append(
        DeclareLaunchArgument(
            "rviz_config_file",
            default_value=PathJoinSubstitution(
                [FindPackageShare("ur_description"), "rviz", "view_robot.rviz"]
            ),
            description="RViz config file (absolute path) to use when launching rviz.",
        )
    )
    declared_arguments.append(
        DeclareLaunchArgument(
            "tf_prefix",
            default_value='""',
            description="Prefix of the joint names, useful for "
            "multi-robot setup. If changed than also joint names in the controllers' configuration "
            "have to be updated.",
        )
    )
    declared_arguments.append(
        DeclareLaunchArgument(
            "use_gazebo",
            default_value="false",
            description="Start Gazebo simulation along with RViz.",
        )
    )

    # Set Gazebo Harmonic environment
    set_gz_version = SetEnvironmentVariable(name='GZ_VERSION', value='harmonic')
    
    # Add gz_ros2_control library path
    gz_ros2_control_path = os.path.join(
        os.path.expanduser('~'),
        'ur5/install/gz_ros2_control/lib'
    )
    set_gz_plugin_path = SetEnvironmentVariable(
        name='GZ_SIM_SYSTEM_PLUGIN_PATH',
        value=gz_ros2_control_path
    )

    # Initialize Arguments
    ur_type = LaunchConfiguration("ur_type")
    safety_limits = LaunchConfiguration("safety_limits")
    safety_pos_margin = LaunchConfiguration("safety_pos_margin")
    safety_k_position = LaunchConfiguration("safety_k_position")
    description_file = LaunchConfiguration("description_file")
    tf_prefix = LaunchConfiguration("tf_prefix")
    rviz_config_file = LaunchConfiguration("rviz_config_file")
    use_gazebo = LaunchConfiguration("use_gazebo")

    robot_description_content = Command(
        [
            PathJoinSubstitution([FindExecutable(name="xacro")]),
            " ",
            description_file,
            " ",
            "safety_limits:=",
            safety_limits,
            " ",
            "safety_pos_margin:=",
            safety_pos_margin,
            " ",
            "safety_k_position:=",
            safety_k_position,
            " ",
            "name:=",
            "ur",
            " ",
            "ur_type:=",
            ur_type,
            " ",
            "tf_prefix:=",
            tf_prefix,
            " ",
            "force_abs_paths:=true",
        ]
    )
    robot_description = {
        "robot_description": ParameterValue(value=robot_description_content, value_type=str)
    }

    joint_state_publisher_node = Node(
        package="joint_state_publisher_gui",
        executable="joint_state_publisher_gui",
        condition=UnlessCondition(use_gazebo),  # Only run when NOT using Gazebo
    )
    robot_state_publisher_node = Node(
        package="robot_state_publisher",
        executable="robot_state_publisher",
        output="both",
        parameters=[robot_description],
    )
    rviz_node = Node(
        package="rviz2",
        executable="rviz2",
        name="rviz2",
        output="log",
        arguments=["-d", rviz_config_file],
    )
    
    gazebo_node = ExecuteProcess(
        cmd=["gz", "sim", "-r", "empty.sdf"],
        output="screen",
        condition=IfCondition(use_gazebo),
    )
    
    spawn_entity_node = Node(
        package="ros_gz_sim",
        executable="create",
        arguments=[
            "-topic", "robot_description",
            "-name", "ur_robot",
            "-z", "0.0",  # Spawn on ground
            # Set initial joint positions to prevent collapse
            "-J", "shoulder_pan_joint", "0.0",
            "-J", "shoulder_lift_joint", "-1.57",
            "-J", "elbow_joint", "0.0",
            "-J", "wrist_1_joint", "-1.57",
            "-J", "wrist_2_joint", "0.0",
            "-J", "wrist_3_joint", "0.0",
            "--allow-renaming",
        ],
        output="screen",
        condition=IfCondition(use_gazebo),
    )
    
    # Delay spawn until Gazebo is fully loaded to prevent collapse before controllers activate
    delayed_spawn = TimerAction(
        period=5.0,
        actions=[spawn_entity_node],
        condition=IfCondition(use_gazebo),
    )

    # Controller spawners (only when using Gazebo)
    load_joint_state_broadcaster = Node(
        package='controller_manager',
        executable='spawner',
        arguments=['joint_state_broadcaster', '--controller-manager', '/controller_manager'],
        output="screen",
        condition=IfCondition(use_gazebo),
    )

    load_joint_trajectory_controller = Node(
        package='controller_manager',
        executable='spawner',
        arguments=['joint_trajectory_controller', '-c', '/controller_manager'],
        output="screen",
        condition=IfCondition(use_gazebo),
    )
    
    # Send initial trajectory command to hold position after controller is loaded
    # Longer time for smoother motion
    # send_initial_trajectory = ExecuteProcess(
    #     cmd=[
    #         'bash', '-c',
    #         'sleep 3 && '
    #         'ros2 topic pub --once /joint_trajectory_controller/joint_trajectory '
    #         'trajectory_msgs/msg/JointTrajectory '
    #         '\'{"joint_names": ["shoulder_pan_joint", "shoulder_lift_joint", "elbow_joint", '
    #         '"wrist_1_joint", "wrist_2_joint", "wrist_3_joint"], '
    #         '"points": [{"positions": [0.0, -1.57, 0.0, -1.57, 0.0, 0.0], '
    #         '"time_from_start": {"sec": 3, "nanosec": 0}}]}\''
    #     ],
    #     output='screen',
    #     condition=IfCondition(use_gazebo),
    # )

    # Delay start of joint_trajectory_controller after joint_state_broadcaster
    delay_joint_trajectory_controller_after_joint_state_broadcaster = RegisterEventHandler(
        event_handler=OnProcessExit(
            target_action=load_joint_state_broadcaster,
            # on_exit=[load_joint_trajectory_controller, send_initial_trajectory],
            on_exit=[load_joint_trajectory_controller],
        ),
        condition=IfCondition(use_gazebo),
    )

    nodes_to_start = [
        set_gz_version,
        set_gz_plugin_path,
        joint_state_publisher_node,
        robot_state_publisher_node,
        rviz_node,
        gazebo_node,
        delayed_spawn,  # Use delayed spawn instead of immediate spawn
        load_joint_state_broadcaster,
        delay_joint_trajectory_controller_after_joint_state_broadcaster,
    ]

    return LaunchDescription(declared_arguments + nodes_to_start)