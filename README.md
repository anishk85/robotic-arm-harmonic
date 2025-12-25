# UR5 Robot with Gazebo Harmonic and MoveIt 2

Complete ROS 2 Humble workspace for UR5 robot simulation in Gazebo Harmonic with MoveIt 2 integration.

## Features

- ✅ UR5 robot in Gazebo Harmonic (gz-sim9)
- ✅ Custom PID effort-based position control
- ✅ MoveIt 2 motion planning with OMPL
- ✅ Interactive marker for easy pose planning
- ✅ Single-command launch file
- ✅ Stable operation with proper joint dynamics

## Quick Start

### Build
```bash
cd ~/ur5
colcon build
source install/setup.bash
```

### Launch
```bash
ros2 launch ur_description ur5_gazebo_moveit.launch.py
```

This launches:
- Gazebo Harmonic with UR5 robot
- ROS 2 controllers (joint_state_broadcaster, joint_trajectory_controller)
- MoveIt 2 with motion planning
- RViz with interactive marker

### Usage

1. **Wait** for RViz to fully load (~10 seconds)
2. **Drag** the orange/yellow interactive marker at the end-effector
3. **Click "Plan"** in the MotionPlanning panel
4. **Click "Execute"** to run the trajectory

## Control Architecture

```
MoveIt 2 → joint_trajectory_controller → GazeboSimSystem (PID) → Gazebo Physics
            (position commands)          (effort commands)
```

### PID Parameters
- **Kp = 200.0** - Position gain
- **Ki = 10.0** - Integral gain (eliminates steady-state error)
- **Kd = 20.0** - Damping gain (reduces overshoot)
- **Update Rate**: 100 Hz

### Joint Dynamics
- **Damping**: 0.0 (no velocity resistance)
- **Friction**: 5.0 (prevents gravity collapse, but allows motion)

### Trajectory Tolerances
- **Path Tolerance**: 10.0 rad (very relaxed for tracking)
- **Goal Tolerance**: 0.25 rad (relaxed for PID convergence)
- **Goal Time**: 15.0 s (generous settling time)

## Packages

### Modified Packages
- **Universal_Robots_ROS2_Description**: UR robot descriptions with Gazebo integration
  - Custom launch files (ur5_gazebo_moveit.launch.py)
  - Joint dynamics tuning (friction=5.0)
  - Controller configuration
- **Universal_Robots_ROS2_Driver**: MoveIt configuration
  - Controller setup for Gazebo
  - RViz config with interactive marker (size=0.3)
- **gz_ros2_control**: Custom build with PID effort control
  - Modified gz_system.cpp for PID implementation
  - Anti-windup integral term (±10.0 clamp)

### Upstream Packages
- **ros-controls**: Standard ros2_control packages
  - controller_manager
  - joint_trajectory_controller
  - ros2_controllers

## System Requirements

- ROS 2 Humble
- Gazebo Harmonic (gz-sim9)
- MoveIt 2
- Ubuntu 22.04

## Troubleshooting

### Robot falls on spawn
- Increase friction in ur_macro.xacro (currently 5.0)
- Increase spawn delay in launch file (currently 5s)

### Trajectory execution fails
- Check tolerances in ur_controllers.yaml
- Verify PID gains in gz_system.cpp
- Monitor logs: `ros2 topic echo /diagnostics`

### Interactive marker not visible
- Check RViz config: Interactive Marker Size should be > 0
- Verify Planning Group is set to "ur_manipulator"

### Position tracking error
- Increase Kp gain (currently 200.0)
- Reduce goal tolerance (currently 0.25 rad)
- Check joint friction isn't too high

## Key Files

- `/src/Universal_Robots_ROS2_Description/launch/ur5_gazebo_moveit.launch.py` - Main launch file
- `/src/Universal_Robots_ROS2_Description/urdf/ur_macro.xacro` - Joint dynamics
- `/src/Universal_Robots_ROS2_Description/config/ur_controllers.yaml` - Controller config
- `/src/gz_ros2_control/gz_ros2_control/src/gz_system.cpp` - PID implementation (lines 820-870)
- `/src/Universal_Robots_ROS2_Driver/ur_moveit_config/rviz/view_robot.rviz` - RViz configuration

## Development

### Rebuild after changes
```bash
# After modifying PID gains
colcon build --packages-select gz_ros2_control

# After changing launch files
colcon build --packages-select ur_description

# After MoveIt config changes
colcon build --packages-select ur_moveit_config

# Source the workspace
source install/setup.bash
```

### Monitor joint states
```bash
ros2 topic echo /joint_states
```

### Check trajectory controller
```bash
ros2 topic echo /joint_trajectory_controller/state
```

## License

See individual package LICENSE files.

## Credits

- Universal Robots ROS 2 packages: https://github.com/UniversalRobots
- gz_ros2_control: https://github.com/ros-controls/gz_ros2_control
- Modified with custom PID control for Gazebo Harmonic integration
