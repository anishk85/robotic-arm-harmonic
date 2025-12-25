#!/usr/bin/env python3
"""
Script to send initial position hold command to prevent robot from falling in Gazebo.
This publishes a trajectory to the current joint positions to activate the controller.
"""

import rclpy
from rclpy.node import Node
from trajectory_msgs.msg import JointTrajectory, JointTrajectoryPoint
from builtin_interfaces.msg import Duration
import sys


class InitialPositionPublisher(Node):
    def __init__(self):
        super().__init__('initial_position_publisher')
        
        # Initial positions from config file
        self.initial_positions = {
            'shoulder_pan_joint': 0.0,
            'shoulder_lift_joint': -1.57,
            'elbow_joint': 0.0,
            'wrist_1_joint': -1.57,
            'wrist_2_joint': 0.0,
            'wrist_3_joint': 0.0
        }
        
        self.publisher = self.create_publisher(
            JointTrajectory,
            '/joint_trajectory_controller/joint_trajectory',
            10
        )
        
        # Wait a bit for controller to be ready
        self.timer = self.create_timer(2.0, self.publish_initial_trajectory)
        self.get_logger().info('Initial position publisher node started')
    
    def publish_initial_trajectory(self):
        """Publish trajectory to hold current position"""
        msg = JointTrajectory()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.joint_names = list(self.initial_positions.keys())
        
        point = JointTrajectoryPoint()
        point.positions = list(self.initial_positions.values())
        point.velocities = [0.0] * len(self.initial_positions)
        point.time_from_start = Duration(sec=0, nanosec=500000000)  # 0.5 seconds
        
        msg.points.append(point)
        
        self.publisher.publish(msg)
        self.get_logger().info('Published initial hold trajectory')
        
        # Shutdown after publishing
        self.timer.cancel()
        rclpy.shutdown()


def main(args=None):
    rclpy.init(args=args)
    node = InitialPositionPublisher()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
