---
sidebar_position: 3
---

# Python Agent → ROS Controller Bridge using rclpy

## Introduction

In this section, we'll explore how to create bridges between Python agents and ROS 2 controllers using the `rclpy` library. This connection is crucial for implementing AI agents that can control robotic systems, forming the bridge between high-level decision-making and low-level actuation.

## Understanding rclpy

`rclpy` is the Python client library for ROS 2. It provides Python bindings for the ROS 2 client library (rcl), enabling Python applications to interact with the ROS 2 ecosystem.

### Key Features of rclpy:
- **Node creation and management**: Create and manage ROS 2 nodes in Python
- **Message passing**: Publish and subscribe to topics
- **Service calls**: Make requests to and provide services
- **Parameter management**: Access and modify node parameters
- **Timer support**: Execute callbacks at regular intervals
- **Action support**: Handle long-running tasks with feedback

## Setting Up rclpy

### Installation
```bash
pip install rclpy
```

### Basic Import Structure
```python
import rclpy
from rclpy.node import Node
```

## Creating a Python Agent Node

### Basic Node Structure

```python
import rclpy
from rclpy.node import Node
from std_msgs.msg import String
import time

class PythonAgentNode(Node):
    def __init__(self):
        super().__init__('python_agent')

        # Create publisher
        self.publisher_ = self.create_publisher(String, 'agent_commands', 10)

        # Create subscriber
        self.subscription = self.create_subscription(
            String,
            'robot_feedback',
            self.feedback_callback,
            10
        )

        # Create timer for periodic actions
        self.timer = self.create_timer(0.5, self.agent_logic)

        self.get_logger().info('Python Agent Node initialized')

    def feedback_callback(self, msg):
        self.get_logger().info(f'Received feedback: {msg.data}')
        # Process robot feedback here

    def agent_logic(self):
        # Implement your AI agent logic here
        command_msg = String()
        command_msg.data = f'Command from agent at {time.time()}'
        self.publisher_.publish(command_msg)
        self.get_logger().info(f'Published: {command_msg.data}')

def main(args=None):
    rclpy.init(args=args)
    agent_node = PythonAgentNode()

    try:
        rclpy.spin(agent_node)
    except KeyboardInterrupt:
        pass
    finally:
        agent_node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

## Advanced Agent Implementation

### State Management for AI Agents

```python
import rclpy
from rclpy.node import Node
from std_msgs.msg import String, Float64MultiArray
from sensor_msgs.msg import JointState
import numpy as np

class AdvancedPythonAgent(Node):
    def __init__(self):
        super().__init__('advanced_python_agent')

        # Agent state
        self.robot_state = None
        self.agent_state = {'position': None, 'velocity': None, 'goal': None}

        # Publishers for different command types
        self.joint_command_publisher = self.create_publisher(
            Float64MultiArray,
            'joint_commands',
            10
        )

        self.velocity_command_publisher = self.create_publisher(
            Float64MultiArray,
            'velocity_commands',
            10
        )

        # Subscribers for robot feedback
        self.joint_state_subscriber = self.create_subscription(
            JointState,
            'joint_states',
            self.joint_state_callback,
            10
        )

        # Timer for agent decision-making
        self.agent_timer = self.create_timer(0.1, self.agent_decision_loop)

        self.get_logger().info('Advanced Python Agent initialized')

    def joint_state_callback(self, msg):
        """Update agent's knowledge of robot state"""
        self.agent_state['position'] = np.array(msg.position)
        self.agent_state['velocity'] = np.array(msg.velocity)

    def agent_decision_loop(self):
        """Main AI decision-making loop"""
        if self.agent_state['position'] is not None:
            # Implement your AI algorithm here
            # Example: simple proportional controller
            if self.agent_state['goal'] is not None:
                command = self.compute_control_command()
                self.publish_command(command)

    def compute_control_command(self):
        """Compute control command based on current state and goal"""
        # Example: simple proportional control
        error = self.agent_state['goal'] - self.agent_state['position']
        command = 0.1 * error  # Simple proportional gain
        return command

    def publish_command(self, command):
        """Publish computed command to robot"""
        cmd_msg = Float64MultiArray()
        cmd_msg.data = command.tolist()
        self.joint_command_publisher.publish(cmd_msg)

def main(args=None):
    rclpy.init(args=args)
    agent = AdvancedPythonAgent()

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

## Integration with Machine Learning Libraries

### Using TensorFlow/Keras with rclpy

```python
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState
from std_msgs.msg import Float64MultiArray
import tensorflow as tf
import numpy as np

class MLControlAgent(Node):
    def __init__(self):
        super().__init__('ml_control_agent')

        # Load pre-trained model
        self.model = self.load_model()

        # Publishers and subscribers
        self.command_publisher = self.create_publisher(
            Float64MultiArray,
            'ml_commands',
            10
        )

        self.state_subscriber = self.create_subscription(
            JointState,
            'joint_states',
            self.state_callback,
            10
        )

        self.timer = self.create_timer(0.05, self.ml_control_loop)

        self.current_state = None
        self.get_logger().info('ML Control Agent initialized')

    def load_model(self):
        """Load pre-trained neural network model"""
        # In practice, you would load a trained model
        # model = tf.keras.models.load_model('path/to/model')
        # For this example, we'll create a simple placeholder
        self.get_logger().info('ML model loaded')
        return None  # Placeholder

    def state_callback(self, msg):
        """Process incoming state information"""
        self.current_state = np.array(msg.position + msg.velocity)

    def ml_control_loop(self):
        """ML-based control loop"""
        if self.current_state is not None:
            # Prepare input for the model
            input_data = self.current_state.reshape(1, -1).astype(np.float32)

            # Inference (placeholder - would use actual model)
            # action = self.model.predict(input_data)
            action = np.random.random(input_data.shape[1])  # Placeholder

            # Publish the action
            cmd_msg = Float64MultiArray()
            cmd_msg.data = action[0].tolist()
            self.command_publisher.publish(cmd_msg)

def main(args=None):
    rclpy.init(args=args)
    agent = MLControlAgent()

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

## Error Handling and Robust Communication

### Implementing Robust Communication Patterns

```python
import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy, HistoryPolicy
from std_msgs.msg import String
import time
from threading import Lock

class RobustAgentNode(Node):
    def __init__(self):
        super().__init__('robust_agent')

        # Create QoS profile for reliable communication
        qos_profile = QoSProfile(
            depth=10,
            reliability=ReliabilityPolicy.RELIABLE,
            history=HistoryPolicy.KEEP_LAST
        )

        # Publishers with QoS settings
        self.command_publisher = self.create_publisher(
            String,
            'robust_commands',
            qos_profile
        )

        # Subscription with QoS settings
        self.feedback_subscriber = self.create_subscription(
            String,
            'system_feedback',
            self.feedback_callback,
            qos_profile
        )

        # State management with thread safety
        self._state_lock = Lock()
        self._last_command_time = time.time()
        self._command_retry_count = 0

        # Timer for command execution
        self.command_timer = self.create_timer(0.1, self.execute_command)

        self.get_logger().info('Robust Agent Node initialized')

    def feedback_callback(self, msg):
        """Handle incoming feedback with error checking"""
        with self._state_lock:
            self.get_logger().info(f'Received feedback: {msg.data}')
            # Reset retry counter on successful communication
            self._command_retry_count = 0

    def execute_command(self):
        """Execute command with retry logic"""
        with self._state_lock:
            # Check if last command was acknowledged
            time_since_last = time.time() - self._last_command_time

            # If no response for 2 seconds, retry or implement fallback
            if time_since_last > 2.0 and self._command_retry_count < 3:
                self._command_retry_count += 1
                self.get_logger().warn(
                    f'Command timeout, retry {self._command_retry_count}'
                )

            # Publish new command
            cmd_msg = String()
            cmd_msg.data = f'Command at {time.time()} - Retry: {self._command_retry_count}'
            self.command_publisher.publish(cmd_msg)
            self._last_command_time = time.time()

def main(args=None):
    rclpy.init(args=args)
    agent = RobustAgentNode()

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

## Integration Patterns

### Publisher-Subscriber Pattern for Sensor Data

```python
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan, Imu
from geometry_msgs.msg import Twist
import numpy as np

class SensorProcessingAgent(Node):
    def __init__(self):
        super().__init__('sensor_processing_agent')

        # Subscribers for different sensor types
        self.laser_sub = self.create_subscription(
            LaserScan,
            'scan',
            self.laser_callback,
            10
        )

        self.imu_sub = self.create_subscription(
            Imu,
            'imu',
            self.imu_callback,
            10
        )

        # Publisher for movement commands
        self.cmd_vel_pub = self.create_publisher(Twist, 'cmd_vel', 10)

        # Agent state
        self.obstacle_detected = False
        self.imu_data = None

        self.get_logger().info('Sensor Processing Agent initialized')

    def laser_callback(self, msg):
        """Process laser scan data"""
        # Check for obstacles in front of robot
        front_range = msg.ranges[len(msg.ranges)//2]  # Front reading

        if front_range < 1.0:  # Obstacle within 1 meter
            self.obstacle_detected = True
            self.get_logger().info('Obstacle detected, stopping robot')
        else:
            self.obstacle_detected = False

    def imu_callback(self, msg):
        """Process IMU data"""
        self.imu_data = {
            'orientation': [msg.orientation.x, msg.orientation.y, msg.orientation.z, msg.orientation.w],
            'angular_velocity': [msg.angular_velocity.x, msg.angular_velocity.y, msg.angular_velocity.z],
            'linear_acceleration': [msg.linear_acceleration.x, msg.linear_acceleration.y, msg.linear_acceleration.z]
        }

    def get_movement_command(self):
        """Generate movement command based on sensor data"""
        cmd = Twist()

        if self.obstacle_detected:
            cmd.linear.x = 0.0
            cmd.angular.z = 0.5  # Turn to avoid obstacle
        else:
            cmd.linear.x = 0.5  # Move forward
            cmd.angular.z = 0.0

        return cmd

def main(args=None):
    rclpy.init(args=args)
    agent = SensorProcessingAgent()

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

## Summary

This section has covered the essential techniques for connecting Python agents to ROS 2 controllers using rclpy. We've explored:

1. **Basic node creation** and message passing
2. **Advanced agent implementations** with state management
3. **Integration with ML libraries** for intelligent control
4. **Robust communication patterns** with error handling
5. **Sensor processing patterns** for real-time decision making

These patterns form the foundation for creating sophisticated AI agents that can effectively control robotic systems through ROS 2. The next section will cover URDF for humanoid robots.