---
sidebar_position: 6
---

# Lab 1: Building Your First ROS 2 Robot Controller

## Overview

In this lab, you will create a complete ROS 2 system that connects a Python AI agent to a simulated robot controller. You'll implement the core concepts learned in this module: nodes, topics, services, and the bridge between Python agents and ROS 2 controllers.

## Learning Objectives

By completing this lab, you will be able to:
- Create and run ROS 2 nodes in Python
- Implement publisher-subscriber communication patterns
- Build a service-based robot control system
- Integrate sensor feedback with AI decision making
- Test your system in a simulated environment

## Prerequisites

Before starting this lab, ensure you have:
- ROS 2 Humble Hawksbill installed
- Python 3.8 or higher
- Basic understanding of Python programming
- Completed the previous sections of Module 1

## Lab Setup

### 1. Create a ROS 2 Package

First, create a workspace and package for your lab:

```bash
# Create workspace directory
mkdir -p ~/ros2_lab_ws/src
cd ~/ros2_lab_ws

# Create the package
colcon build
source install/setup.bash

# Navigate to source directory
cd src
ros2 pkg create --build-type ament_python robot_controller_lab
cd robot_controller_lab
```

### 2. Create the Package Structure

Create the following directory structure in your package:

```
robot_controller_lab/
├── robot_controller_lab/
│   ├── __init__.py
│   ├── robot_controller.py
│   ├── ai_agent.py
│   ├── robot_service.py
│   └── lab_tester.py
├── test/
├── setup.py
├── setup.cfg
└── package.xml
```

## Part 1: Basic Robot Controller Node

Create the `robot_controller.py` file with the following content:

```python
#!/usr/bin/env python3
"""
Basic Robot Controller Node
"""
import rclpy
from rclpy.node import Node
from std_msgs.msg import Float64MultiArray, String
from geometry_msgs.msg import Twist
import numpy as np
import math

class RobotController(Node):
    def __init__(self):
        super().__init__('robot_controller')

        # Create publishers for different types of commands
        self.joint_command_publisher = self.create_publisher(
            Float64MultiArray,
            'joint_commands',
            10
        )

        self.velocity_command_publisher = self.create_publisher(
            Twist,
            'cmd_vel',
            10
        )

        self.status_publisher = self.create_publisher(
            String,
            'robot_status',
            10
        )

        # Create timer for robot behavior
        self.timer = self.create_timer(0.1, self.robot_behavior)

        # Robot state
        self.joint_positions = [0.0, 0.0, 0.0, 0.0, 0.0, 0.0]
        self.time_counter = 0.0

        self.get_logger().info('Robot Controller initialized')

    def robot_behavior(self):
        """Simulate robot behavior and publish commands"""
        # Update joint positions with oscillating pattern
        self.time_counter += 0.1
        for i in range(len(self.joint_positions)):
            self.joint_positions[i] = math.sin(self.time_counter + i * 0.5) * 0.3

        # Publish joint commands
        joint_msg = Float64MultiArray()
        joint_msg.data = self.joint_positions
        self.joint_command_publisher.publish(joint_msg)

        # Publish velocity command (for mobile base)
        vel_msg = Twist()
        vel_msg.linear.x = 0.2 * math.sin(self.time_counter * 0.5)  # Forward/back motion
        vel_msg.angular.z = 0.3 * math.sin(self.time_counter * 0.3)  # Rotational motion
        self.velocity_command_publisher.publish(vel_msg)

        # Publish status
        status_msg = String()
        status_msg.data = f'Robot running - Joint positions: {self.joint_positions[:3]}'
        self.status_publisher.publish(status_msg)

def main(args=None):
    rclpy.init(args=args)
    controller = RobotController()

    try:
        rclpy.spin(controller)
    except KeyboardInterrupt:
        pass
    finally:
        controller.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

## Part 2: AI Agent Node

Create the `ai_agent.py` file:

```python
#!/usr/bin/env python3
"""
AI Agent that monitors and controls the robot
"""
import rclpy
from rclpy.node import Node
from std_msgs.msg import Float64MultiArray, String
from geometry_msgs.msg import Twist
from example_interfaces.srv import SetBool
import numpy as np

class AIAgent(Node):
    def __init__(self):
        super().__init__('ai_agent')

        # Robot state tracking
        self.current_joint_positions = [0.0, 0.0, 0.0, 0.0, 0.0, 0.0]
        self.target_joint_positions = [0.1, 0.2, 0.3, 0.1, 0.2, 0.3]

        # Publishers
        self.command_publisher = self.create_publisher(
            Float64MultiArray,
            'ai_joint_commands',
            10
        )

        # Subscribers
        self.joint_state_subscriber = self.create_subscription(
            Float64MultiArray,
            'joint_commands',
            self.joint_state_callback,
            10
        )

        self.status_subscriber = self.create_subscription(
            String,
            'robot_status',
            self.status_callback,
            10
        )

        # Timer for AI decision making
        self.ai_timer = self.create_timer(0.5, self.ai_decision_loop)

        self.get_logger().info('AI Agent initialized')

    def joint_state_callback(self, msg):
        """Process incoming joint state data"""
        if len(msg.data) >= 6:
            self.current_joint_positions = list(msg.data)
            self.get_logger().info(f'AI received joint positions: {self.current_joint_positions[:3]}')

    def status_callback(self, msg):
        """Process robot status updates"""
        self.get_logger().info(f'Robot status: {msg.data}')

    def ai_decision_loop(self):
        """Main AI decision making loop"""
        # Calculate error between current and target positions
        error = [
            target - current
            for target, current in zip(self.target_joint_positions, self.current_joint_positions)
        ]

        # Check if we're close enough to target (within 0.05 radians)
        if all(abs(e) < 0.05 for e in error):
            self.get_logger().info('Robot is at target position')
            return

        # Generate control commands (simple proportional control)
        control_commands = [
            target + error[i] * 0.1  # 10% of error correction
            for i, (target, error_val) in enumerate(zip(self.target_joint_positions, error))
        ]

        # Publish control commands
        cmd_msg = Float64MultiArray()
        cmd_msg.data = control_commands
        self.command_publisher.publish(cmd_msg)

        self.get_logger().info(f'AI sent control commands: {control_commands[:3]}')

def main(args=None):
    rclpy.init(args=args)
    agent = AIAgent()

    try:
        rclpy.spin(agent)
    except KeyboardInterrupt:
        pass
    finally:
        agent.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

## Part 3: Robot Service Node

Create the `robot_service.py` file:

```python
#!/usr/bin/env python3
"""
Robot Service for handling high-level commands
"""
import rclpy
from rclpy.node import Node
from example_interfaces.srv import SetBool
from std_msgs.msg import String

class RobotService(Node):
    def __init__(self):
        super().__init__('robot_service')

        # Create service server
        self.srv = self.create_service(
            SetBool,
            'robot_enable',
            self.enable_robot_callback
        )

        # Create publisher for service status
        self.service_status_publisher = self.create_publisher(
            String,
            'service_status',
            10
        )

        self.robot_enabled = False
        self.get_logger().info('Robot Service initialized')

    def enable_robot_callback(self, request, response):
        """Handle robot enable/disable requests"""
        self.robot_enabled = request.data
        self.get_logger().info(f'Robot {"enabled" if self.robot_enabled else "disabled"}')

        # Publish service status
        status_msg = String()
        status_msg.data = f'Robot {"enabled" if self.robot_enabled else "disabled"} via service'
        self.service_status_publisher.publish(status_msg)

        # Set response
        response.success = True
        response.message = f'Robot {"enabled" if self.robot_enabled else "disabled"}'

        return response

def main(args=None):
    rclpy.init(args=args)
    service = RobotService()

    try:
        rclpy.spin(service)
    except KeyboardInterrupt:
        pass
    finally:
        service.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

## Part 4: Lab Tester Node

Create the `lab_tester.py` file to test your implementation:

```python
#!/usr/bin/env python3
"""
Lab Tester - Tests the robot controller system
"""
import rclpy
from rclpy.node import Node
from std_msgs.msg import Float64MultiArray, String
from example_interfaces.srv import SetBool
import time

class LabTester(Node):
    def __init__(self):
        super().__init__('lab_tester')

        # Subscribers to monitor system
        self.joint_command_subscriber = self.create_subscription(
            Float64MultiArray,
            'joint_commands',
            self.joint_command_callback,
            10
        )

        self.status_subscriber = self.create_subscription(
            String,
            'robot_status',
            self.status_callback,
            10
        )

        # Service client for robot enable/disable
        self.enable_client = self.create_client(SetBool, 'robot_enable')

        # Wait for service
        while not self.enable_client.wait_for_service(timeout_sec=1.0):
            self.get_logger().info('Waiting for robot_enable service...')

        # Timer for testing
        self.test_timer = self.create_timer(3.0, self.run_test_sequence)
        self.test_step = 0

        self.get_logger().info('Lab Tester initialized')

    def joint_command_callback(self, msg):
        """Monitor joint commands"""
        self.get_logger().info(f'Tester: Received joint commands: {list(msg.data)[:3]}')

    def status_callback(self, msg):
        """Monitor robot status"""
        if 'running' in msg.data.lower():
            self.get_logger().info(f'Tester: {msg.data}')

    def run_test_sequence(self):
        """Run automated test sequence"""
        if self.test_step == 0:
            self.get_logger().info('TEST STEP 1: Enabling robot')
            self.enable_robot(True)
        elif self.test_step == 1:
            self.get_logger().info('TEST STEP 2: Monitoring robot operation')
            # Just monitor - no action needed
        elif self.test_step == 2:
            self.get_logger().info('TEST STEP 3: Disabling robot')
            self.enable_robot(False)
        elif self.test_step == 3:
            self.get_logger().info('TEST STEP 4: Final monitoring')
            # Just monitor - no action needed

        self.test_step = (self.test_step + 1) % 4

    def enable_robot(self, enable):
        """Enable or disable the robot via service"""
        request = SetBool.Request()
        request.data = enable
        future = self.enable_client.call_async(request)
        future.add_done_callback(self.enable_response_callback)

    def enable_response_callback(self, future):
        """Handle service response"""
        try:
            response = future.result()
            self.get_logger().info(f'Service response: {response.message}')
        except Exception as e:
            self.get_logger().error(f'Service call failed: {e}')

def main(args=None):
    rclpy.init(args=args)
    tester = LabTester()

    try:
        rclpy.spin(tester)
    except KeyboardInterrupt:
        pass
    finally:
        tester.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

## Part 5: Setup Files

### Update setup.py:

```python
from setuptools import setup

package_name = 'robot_controller_lab'

setup(
    name=package_name,
    version='0.0.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Your Name',
    maintainer_email='your.email@example.com',
    description='Robot controller lab for ROS 2',
    license='Apache License 2.0',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'robot_controller = robot_controller_lab.robot_controller:main',
            'ai_agent = robot_controller_lab.ai_agent:main',
            'robot_service = robot_controller_lab.robot_service:main',
            'lab_tester = robot_controller_lab.lab_tester:main',
        ],
    },
)
```

### Update package.xml:

```xml
<?xml version="1.0"?>
<?xml-model href="http://download.ros.org/schema/package_format3.xsd" schematypens="http://www.w3.org/2001/XMLSchema"?>
<package format="3">
  <name>robot_controller_lab</name>
  <version>0.0.0</version>
  <description>Robot controller lab for ROS 2</description>
  <maintainer email="your.email@example.com">Your Name</maintainer>
  <license>Apache License 2.0</license>

  <test_depend>ament_copyright</test_depend>
  <test_depend>ament_flake8</test_depend>
  <test_depend>ament_pep257</test_depend>
  <test_depend>python3-pytest</test_depend>

  <export>
    <build_type>ament_python</build_type>
  </export>
</package>
```

## Running the Lab

### 1. Build the package:

```bash
cd ~/ros2_lab_ws
colcon build --packages-select robot_controller_lab
source install/setup.bash
```

### 2. Run the nodes in separate terminals:

**Terminal 1:**
```bash
ros2 run robot_controller_lab robot_controller
```

**Terminal 2:**
```bash
ros2 run robot_controller_lab ai_agent
```

**Terminal 3:**
```bash
ros2 run robot_controller_lab robot_service
```

**Terminal 4:**
```bash
ros2 run robot_controller_lab lab_tester
```

### 3. Monitor the system:

**Terminal 5:**
```bash
# View all topics
ros2 topic list

# Monitor joint commands
ros2 topic echo /joint_commands

# Monitor robot status
ros2 topic echo /robot_status
```

## Lab Exercises

### Exercise 1: Modify Robot Behavior
Modify the `robot_controller.py` to implement a different movement pattern (e.g., circular motion for the mobile base).

### Exercise 2: Enhance AI Agent
Update the AI agent to respond to external commands. Create a new topic `/ai_target` where external nodes can send target positions.

### Exercise 3: Add Safety Features
Implement safety features in the AI agent that prevent joint positions from exceeding safe limits.

## Verification

To verify your implementation works correctly:

1. All nodes should start without errors
2. You should see messages being published and received
3. The lab tester should successfully call the robot service
4. Joint positions should update in a controlled manner
5. The AI agent should respond to robot state changes

## Troubleshooting

- If nodes fail to find each other, ensure you're using the same ROS_DOMAIN_ID
- Check that the package is properly built and sourced
- Use `ros2 topic list` and `ros2 service list` to verify communication channels
- Use `rqt_graph` to visualize the node connections

## Summary

This lab demonstrates the complete pipeline from Python AI agent to ROS 2 robot controller. You've implemented:
- Publisher-subscriber communication patterns
- Service-based robot control
- AI decision making with sensor feedback
- System testing and verification

These skills form the foundation for more complex robotic systems that you'll build in subsequent modules.