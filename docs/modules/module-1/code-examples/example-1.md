---
sidebar_position: 5
---

# ROS 2 Code Examples: Python Agent to Robot Controller

## Overview

This section provides practical code examples demonstrating how to connect Python agents to ROS 2 controllers using rclpy. Each example builds upon the previous one, starting with basic concepts and progressing to more complex implementations.

## Example 1: Basic Publisher-Subscriber Communication

### Publisher Node: robot_controller.py

```python
#!/usr/bin/env python3
"""
Basic robot controller that publishes joint commands
"""
import rclpy
from rclpy.node import Node
from std_msgs.msg import Float64MultiArray
import time
import math

class RobotController(Node):
    def __init__(self):
        super().__init__('robot_controller')

        # Create publisher for joint commands
        self.joint_command_publisher = self.create_publisher(
            Float64MultiArray,
            '/joint_commands',
            10
        )

        # Timer to publish commands at regular intervals
        self.timer = self.create_timer(0.1, self.publish_joint_commands)

        # Initialize joint positions
        self.joint_positions = [0.0, 0.0, 0.0, 0.0, 0.0, 0.0]  # 6 joints
        self.time_counter = 0.0

        self.get_logger().info('Robot Controller initialized')

    def publish_joint_commands(self):
        """Publish joint position commands"""
        msg = Float64MultiArray()

        # Generate oscillating joint positions (sine wave pattern)
        self.time_counter += 0.1
        for i in range(len(self.joint_positions)):
            self.joint_positions[i] = math.sin(self.time_counter + i * 0.5) * 0.5

        msg.data = self.joint_positions
        self.joint_command_publisher.publish(msg)

        self.get_logger().info(f'Published joint commands: {list(msg.data)}')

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

### Subscriber Node: agent_monitor.py

```python
#!/usr/bin/env python3
"""
Agent that monitors robot joint commands
"""
import rclpy
from rclpy.node import Node
from std_msgs.msg import Float64MultiArray

class AgentMonitor(Node):
    def __init__(self):
        super().__init__('agent_monitor')

        # Create subscriber for joint commands
        self.subscription = self.create_subscription(
            Float64MultiArray,
            '/joint_commands',
            self.joint_command_callback,
            10
        )

        self.get_logger().info('Agent Monitor initialized')

    def joint_command_callback(self, msg):
        """Process incoming joint commands"""
        joint_values = list(msg.data)
        self.get_logger().info(f'Agent received joint commands: {joint_values}')

        # Example: Check if any joint is moving beyond safe limits
        for i, value in enumerate(joint_values):
            if abs(value) > 1.5:
                self.get_logger().warn(f'Joint {i} exceeds safe limit: {value}')

def main(args=None):
    rclpy.init(args=args)
    monitor = AgentMonitor()

    try:
        rclpy.spin(monitor)
    except KeyboardInterrupt:
        pass
    finally:
        monitor.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

## Example 2: Service-Based Robot Control

### Service Server: robot_service.py

```python
#!/usr/bin/env python3
"""
Robot service that accepts movement commands
"""
import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile
from std_msgs.msg import String
from example_interfaces.srv import Trigger

class RobotService(Node):
    def __init__(self):
        super().__init__('robot_service')

        # Create service server
        self.srv = self.create_service(
            Trigger,
            '/robot_move',
            self.move_robot_callback
        )

        # Create publisher for movement status
        self.status_publisher = self.create_publisher(
            String,
            '/robot_status',
            QoSProfile(depth=10)
        )

        self.is_moving = False
        self.get_logger().info('Robot Service initialized')

    def move_robot_callback(self, request, response):
        """Handle robot movement request"""
        self.get_logger().info('Received move request')

        # Simulate robot movement
        self.is_moving = True

        # Publish status update
        status_msg = String()
        status_msg.data = 'Robot moving to requested position'
        self.status_publisher.publish(status_msg)

        # Simulate movement completion after 2 seconds
        import time
        time.sleep(2)

        self.is_moving = False
        status_msg.data = 'Robot movement completed'
        self.status_publisher.publish(status_msg)

        # Set service response
        response.success = True
        response.message = 'Robot movement completed successfully'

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

### Service Client: agent_controller.py

```python
#!/usr/bin/env python3
"""
AI agent that controls robot via service calls
"""
import rclpy
from rclpy.node import Node
from example_interfaces.srv import Trigger
import time

class AgentController(Node):
    def __init__(self):
        super().__init__('agent_controller')

        # Create service client
        self.cli = self.create_client(Trigger, '/robot_move')

        # Wait for service to be available
        while not self.cli.wait_for_service(timeout_sec=1.0):
            self.get_logger().info('Waiting for robot service...')

        # Create timer to periodically send commands
        self.timer = self.create_timer(5.0, self.send_move_command)
        self.command_count = 0

        self.get_logger().info('Agent Controller initialized')

    def send_move_command(self):
        """Send move command to robot service"""
        self.get_logger().info(f'Sending move command #{self.command_count}')

        # Create and send request
        request = Trigger.Request()
        future = self.cli.call_async(request)

        # Add callback for response
        future.add_done_callback(self.service_response_callback)

        self.command_count += 1

    def service_response_callback(self, future):
        """Handle service response"""
        try:
            response = future.result()
            if response.success:
                self.get_logger().info(f'Service response: {response.message}')
            else:
                self.get_logger().error(f'Service failed: {response.message}')
        except Exception as e:
            self.get_logger().error(f'Service call failed: {e}')

def main(args=None):
    rclpy.init(args=args)
    controller = AgentController()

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

## Example 3: Advanced AI Agent with Sensor Integration

### Advanced Agent: ai_robot_agent.py

```python
#!/usr/bin/env python3
"""
Advanced AI agent with sensor integration and decision making
"""
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState
from std_msgs.msg import Float64MultiArray, String
from geometry_msgs.msg import Twist
import numpy as np
from collections import deque
import math

class AIRobotAgent(Node):
    def __init__(self):
        super().__init__('ai_robot_agent')

        # Robot state tracking
        self.joint_states = None
        self.target_positions = np.array([0.0, 0.0, 0.0, 0.0, 0.0, 0.0])
        self.velocity_history = deque(maxlen=10)  # Keep last 10 velocity readings

        # Publishers
        self.joint_command_publisher = self.create_publisher(
            Float64MultiArray,
            '/joint_commands',
            10
        )

        self.status_publisher = self.create_publisher(
            String,
            '/agent_status',
            10
        )

        # Subscribers
        self.joint_state_subscriber = self.create_subscription(
            JointState,
            '/joint_states',
            self.joint_state_callback,
            10
        )

        # Timer for AI decision making
        self.ai_timer = self.create_timer(0.05, self.ai_decision_loop)  # 20 Hz

        self.get_logger().info('AI Robot Agent initialized')

    def joint_state_callback(self, msg):
        """Process incoming joint state data"""
        if len(msg.position) >= 6:
            self.joint_states = np.array(msg.position[:6])

            # Calculate and store velocity
            if len(self.velocity_history) > 0:
                last_positions = self.velocity_history[-1]
                current_velocity = (self.joint_states - last_positions) / 0.05  # dt = 0.05s
                self.velocity_history.append(current_velocity)
            else:
                self.velocity_history.append(self.joint_states.copy())

    def ai_decision_loop(self):
        """Main AI decision making loop"""
        if self.joint_states is not None:
            # Example AI behaviors:

            # 1. Move to target position with PID control
            control_commands = self.compute_pid_control()

            # 2. Check for safety conditions
            if self.check_safety_conditions():
                # Publish safe control commands
                self.publish_joint_commands(control_commands)

                # Publish status
                status_msg = String()
                status_msg.data = f'AI controlling robot, target: {self.target_positions[:3]}'
                self.status_publisher.publish(status_msg)
            else:
                # Emergency stop if safety conditions are violated
                self.emergency_stop()
                self.get_logger().error('Safety violation detected - emergency stop!')
        else:
            self.get_logger().warn('No joint state data available')

    def compute_pid_control(self):
        """Compute PID control for joint positioning"""
        if self.joint_states is None:
            return np.zeros(6)

        # PID parameters
        kp = 2.0  # Proportional gain
        ki = 0.1  # Integral gain
        kd = 0.5  # Derivative gain

        # Calculate error
        error = self.target_positions - self.joint_states

        # Calculate integral (simple approximation)
        integral = np.zeros_like(error)
        if len(self.velocity_history) > 1:
            # Use trapezoidal rule for integral approximation
            integral = np.sum([self.velocity_history[i] for i in range(len(self.velocity_history))], axis=0) * 0.05

        # Calculate derivative (velocity)
        derivative = np.zeros_like(error)
        if len(self.velocity_history) > 1:
            derivative = self.velocity_history[-1]

        # PID control law
        control_output = kp * error + ki * integral + kd * derivative

        # Limit control output to safe ranges
        control_output = np.clip(control_output, -1.0, 1.0)

        return control_output

    def check_safety_conditions(self):
        """Check if it's safe to continue robot operation"""
        if self.joint_states is None:
            return False

        # Check joint limits
        joint_limits = np.array([2.0, 2.0, 2.0, 2.0, 2.0, 2.0])  # rad
        if np.any(np.abs(self.joint_states) > joint_limits):
            self.get_logger().warn('Joint limit exceeded')
            return False

        # Check for excessive velocity
        if len(self.velocity_history) > 0:
            current_velocity = self.velocity_history[-1]
            max_velocity = 2.0  # rad/s
            if np.any(np.abs(current_velocity) > max_velocity):
                self.get_logger().warn('Excessive velocity detected')
                return False

        # All safety checks passed
        return True

    def publish_joint_commands(self, commands):
        """Publish computed joint commands"""
        msg = Float64MultiArray()
        msg.data = commands.tolist()
        self.joint_command_publisher.publish(msg)

    def emergency_stop(self):
        """Emergency stop - send zero commands"""
        zero_commands = Float64MultiArray()
        zero_commands.data = [0.0, 0.0, 0.0, 0.0, 0.0, 0.0]
        self.joint_command_publisher.publish(zero_commands)

def main(args=None):
    rclpy.init(args=args)
    agent = AIRobotAgent()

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

## Example 4: URDF Integration and Robot State Publishing

### Robot State Publisher: robot_state_publisher.py

```python
#!/usr/bin/env python3
"""
Publish robot state for visualization and simulation
"""
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState
from tf2_ros import TransformBroadcaster
from geometry_msgs.msg import TransformStamped
import math
import time

class RobotStatePublisher(Node):
    def __init__(self):
        super().__init__('robot_state_publisher')

        # Create joint state publisher
        self.joint_state_publisher = self.create_publisher(
            JointState,
            '/joint_states',
            10
        )

        # Create transform broadcaster for TF
        self.tf_broadcaster = TransformBroadcaster(self)

        # Timer for publishing state
        self.timer = self.create_timer(0.05, self.publish_robot_state)  # 20 Hz

        # Initialize joint names and positions
        self.joint_names = [
            'torso_to_head',
            'torso_to_left_upper_arm',
            'left_upper_arm_to_lower_arm',
            'base_to_left_upper_leg',
            'left_upper_leg_to_lower_leg',
            'torso_to_right_upper_arm'
        ]

        self.joint_positions = [0.0] * len(self.joint_names)
        self.time_counter = 0.0

        self.get_logger().info('Robot State Publisher initialized')

    def publish_robot_state(self):
        """Publish current robot state"""
        # Create joint state message
        msg = JointState()
        msg.name = self.joint_names

        # Update joint positions with oscillating pattern
        self.time_counter += 0.05
        for i in range(len(self.joint_positions)):
            self.joint_positions[i] = math.sin(self.time_counter + i * 0.3) * 0.5

        msg.position = self.joint_positions
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.header.frame_id = 'base_link'

        # Publish joint states
        self.joint_state_publisher.publish(msg)

        # Publish transforms for each joint
        self.publish_transforms()

    def publish_transforms(self):
        """Publish transforms for robot visualization"""
        # Base to torso transform
        t = TransformStamped()
        t.header.stamp = self.get_clock().now().to_msg()
        t.header.frame_id = 'odom'
        t.child_frame_id = 'base_link'
        t.transform.translation.x = 0.0
        t.transform.translation.y = 0.0
        t.transform.translation.z = 0.0
        t.transform.rotation.x = 0.0
        t.transform.rotation.y = 0.0
        t.transform.rotation.z = 0.0
        t.transform.rotation.w = 1.0
        self.tf_broadcaster.sendTransform(t)

def main(args=None):
    rclpy.init(args=args)
    publisher = RobotStatePublisher()

    try:
        rclpy.spin(publisher)
    except KeyboardInterrupt:
        pass
    finally:
        publisher.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

## Running the Examples

### 1. Launch individual nodes:

```bash
# Terminal 1: Launch robot controller
python3 robot_controller.py

# Terminal 2: Launch agent monitor
python3 agent_monitor.py
```

### 2. Or use a launch file:

Create `robot_agent_launch.py`:

```python
#!/usr/bin/env python3
"""
Launch file for robot agent system
"""
from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        Node(
            package='your_package',
            executable='robot_controller',
            name='robot_controller'
        ),
        Node(
            package='your_package',
            executable='agent_monitor',
            name='agent_monitor'
        ),
        Node(
            package='your_package',
            executable='ai_robot_agent',
            name='ai_robot_agent'
        ),
    ])
```

## Summary

These examples demonstrate various aspects of connecting Python agents to ROS 2 controllers:

1. **Basic Communication**: Simple publisher-subscriber pattern
2. **Service Integration**: Request-response communication for commands
3. **Advanced AI Control**: Integration with sensor data and decision making
4. **State Publishing**: Integration with URDF and TF for visualization

Each example builds upon the previous one, showing how to create increasingly sophisticated robot control systems. The code follows ROS 2 best practices and includes proper error handling and safety considerations.