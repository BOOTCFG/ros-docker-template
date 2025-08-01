import os
from launch import LaunchDescription
from launch.actions import (
    DeclareLaunchArgument,
    IncludeLaunchDescription,
    GroupAction,
    OpaqueFunction,
    ExecuteProcess,
)
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node, PushRosNamespace, SetRemap
from launch.substitutions import EnvironmentVariable, LaunchConfiguration, PathJoinSubstitution
from launch_ros.substitutions import FindPackageShare

def create_health_status_file():
    with open("/var/tmp/health_status.txt", "w") as file:
        file.write("healthy")

def launch_setup(context, *args, **kwargs):
    launch_file = LaunchConfiguration("launch_file").perform(context)
    serial_baudrate = LaunchConfiguration("serial_baudrate").perform(context)
    serial_port = LaunchConfiguration("serial_port").perform(context)
    robot_namespace = LaunchConfiguration("robot_namespace").perform(context)
    device_namespace = LaunchConfiguration("device_namespace").perform(context)

    if device_namespace:
        frame_id = device_namespace + "_link"
    else:
        frame_id = "laser"

    __DEVICE_NAME___actions = []

    # Remappings
    if robot_namespace:
        __DEVICE_NAME___actions.append(SetRemap("/tf", f"/{robot_namespace}/tf"))
        __DEVICE_NAME___actions.append(SetRemap("/tf_static", f"/{robot_namespace}/tf_static"))

    # Device Namespace
    __DEVICE_NAME___actions.append(PushRosNamespace(device_namespace))

    # __DEVICE_NAME__
    __DEVICE_NAME___path = PathJoinSubstitution([FindPackageShare("__REPO_NAME__"), "launch", launch_file])
    __DEVICE_NAME___actions.append(
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource([__DEVICE_NAME___path]),
            launch_arguments={
                "frame_id": frame_id,
                "serial_baudrate": serial_baudrate,
                "serial_port": serial_port,
            }.items(),
        )
    )

    __DEVICE_NAME___ns = GroupAction(actions=__DEVICE_NAME___actions)

    # Retrieve the healthcheck argument
    healthcheck = LaunchConfiguration("healthcheck").perform(context)

    # Conditional file creation based on the healthcheck argument
    if healthcheck == 'False':
        create_health_status_file()

    # Define the healthcheck node
    healthcheck_node = Node(
        package="healthcheck_pkg",
        executable="healthcheck_node",
        name="healthcheck___DEVICE_NAME__",
        namespace=device_namespace,
        output="screen",
        condition=IfCondition(healthcheck)
    )

    return [PushRosNamespace(robot_namespace), __DEVICE_NAME___ns, healthcheck_node]


def generate_launch_description():
    return LaunchDescription(
        [
            DeclareLaunchArgument(
                "launch_file",
                default_value="__DEVICE_NAME__.launch.py",
                description="Select launch file from repo `__REPO_NAME__`",
            ),
            DeclareLaunchArgument(
                "serial_baudrate",
                default_value="115200",
                description="Specifying usb port baudrate to connected device",
            ),
            DeclareLaunchArgument(
                "serial_port",
                default_value="/dev/ttyUSB0",
                description="Specifying usb port to connected device",
            ),
            DeclareLaunchArgument(
                "robot_namespace",
                default_value=EnvironmentVariable("ROBOT_NAMESPACE", default_value=""),
                description="Namespace which will appear in front of all topics (including /tf and /tf_static).",
            ),
            DeclareLaunchArgument(
                "device_namespace",
                default_value="",
                description="Sensor namespace that will appear before all non absolute topics and TF frames, used for distinguishing multiple cameras on the same robot.",
            ),
            DeclareLaunchArgument(
                "healthcheck",
                default_value="False",
                description="Enable health check for __DEVICE_NAME__.",
            ),
            OpaqueFunction(function=launch_setup),
        ]
    )
