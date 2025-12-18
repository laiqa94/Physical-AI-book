---
sidebar_position: 2
---

# Core ROS 2 Concepts: Nodes, Topics, and Services

## Introduction

ROS 2 (Robot Operating System 2) is built around a distributed computing architecture that enables communication between different software components called "nodes". Understanding the fundamental concepts of Nodes, Topics, and Services is crucial for developing robotic applications.

## Nodes: The Building Blocks

### What is a Node?

A **Node** is the fundamental building block of a ROS 2 system. It's a process that performs computation and can communicate with other nodes. Think of nodes as the "organs" of the robotic nervous system - each performing a specific function while communicating with others.

### Key Characteristics of Nodes:
- **Modularity**: Each node typically performs one specific task
- **Communication**: Nodes communicate through topics, services, and actions
- **Lifecycle**: Nodes can be started, stopped, and managed dynamically
- **Namespacing**: Nodes can be organized in namespaces for better organization

### Creating a Node in Python:

```python
import rclpy
from rclpy.node import Node

class MinimalPublisher(Node):
    def __init__(self):
        super().__init__('minimal_publisher')
        self.publisher_ = self.create_publisher(String, 'topic', 10)
        timer_period = 0.5  # seconds
        self.timer = self.create_timer(timer_period, self.timer_callback)
        self.i = 0

    def timer_callback(self):
        msg = String()
        msg.data = 'Hello World: %d' % self.i
        self.publisher_.publish(msg)
        self.get_logger().info('Publishing: "%s"' % msg.data)
        self.i += 1
```

## Topics: Unidirectional Communication

### What is a Topic?

A **Topic** is a named bus over which nodes exchange messages. It follows a publish-subscribe pattern where one or more nodes publish messages to a topic, and one or more nodes subscribe to that topic to receive messages.

### Key Characteristics of Topics:
- **Anonymous**: Publishers and subscribers are unaware of each other
- **Loose coupling**: Changes in one node don't directly affect others
- **Broadcast**: Messages are sent to all subscribers
- **Asynchronous**: Communication happens without direct coordination

### Topic Communication Flow:
1. A publisher node sends messages to a topic
2. The ROS 2 middleware (DDS) routes messages to all subscribers
3. Subscribers receive messages asynchronously
4. Multiple publishers and subscribers can use the same topic

### Example Publisher:

```python
import rclpy
from rclpy.node import Node
from std_msgs.msg import String

class Talker(Node):
    def __init__(self):
        super().__init__('talker')
        self.publisher = self.create_publisher(String, 'chatter', 10)
        timer_period = 0.5
        self.timer = self.create_timer(timer_period, self.timer_callback)
        self.i = 0

    def timer_callback(self):
        msg = String()
        msg.data = f'Hello World: {self.i}'
        self.publisher.publish(msg)
        self.get_logger().info(f'Publishing: {msg.data}')
        self.i += 1
```

### Example Subscriber:

```python
import rclpy
from rclpy.node import Node
from std_msgs.msg import String

class Listener(Node):
    def __init__(self):
        super().__init__('listener')
        self.subscription = self.create_subscription(
            String,
            'chatter',
            self.listener_callback,
            10)
        self.subscription  # prevent unused variable warning

    def listener_callback(self, msg):
        self.get_logger().info(f'I heard: {msg.data}')
```

## Services: Request-Response Communication

### What is a Service?

A **Service** enables synchronous, request-response communication between nodes. Unlike topics which are asynchronous, services provide a direct call-and-response pattern similar to remote procedure calls (RPC).

### Key Characteristics of Services:
- **Synchronous**: Client waits for a response from the server
- **Direct**: One-to-one communication between client and server
- **Reliable**: Request is guaranteed to reach the service server
- **Bidirectional**: Client sends request, server sends response

### Service Communication Flow:
1. A service server advertises a service
2. A service client makes a request to the service
3. The service server processes the request and sends a response
4. The client receives the response and continues execution

### Example Service Definition (add to srv/AddTwoInts.srv):
```
int64 a
int64 b
---
int64 sum
```

### Example Service Server:

```python
import rclpy
from rclpy.node import Node
from example_interfaces.srv import AddTwoInts

class MinimalService(Node):
    def __init__(self):
        super().__init__('minimal_service')
        self.srv = self.create_service(AddTwoInts, 'add_two_ints', self.add_two_ints_callback)

    def add_two_ints_callback(self, request, response):
        response.sum = request.a + request.b
        self.get_logger().info(f'Returning {response.sum}')
        return response
```

### Example Service Client:

```python
import rclpy
from rclpy.node import Node
from example_interfaces.srv import AddTwoInts

class MinimalClient(Node):
    def __init__(self):
        super().__init__('minimal_client')
        self.cli = self.create_client(AddTwoInts, 'add_two_ints')
        while not self.cli.wait_for_service(timeout_sec=1.0):
            self.get_logger().info('Service not available, waiting again...')
        self.req = AddTwoInts.Request()

    def send_request(self, a, b):
        self.req.a = a
        self.req.b = b
        self.future = self.cli.call_async(self.req)
        rclpy.spin_until_future_complete(self, self.future)
        return self.future.result()
```

## Comparison: Topics vs Services

| Aspect | Topics | Services |
|--------|--------|----------|
| Communication Pattern | Publish-Subscribe | Request-Response |
| Synchronization | Asynchronous | Synchronous |
| Coupling | Loose | Tight |
| Reliability | Best-effort | Guaranteed delivery |
| Use Case | Continuous data streams | One-time requests |

## Quality of Service (QoS) in ROS 2

ROS 2 introduces Quality of Service policies that allow you to control the behavior of communication between nodes:

- **Reliability**: Reliable vs. best-effort delivery
- **Durability**: Volatile vs. transient-local history
- **History**: Keep-all vs. keep-last policies
- **Deadline**: Time constraints for message delivery

Example with QoS settings:

```python
from rclpy.qos import QoSProfile, ReliabilityPolicy, HistoryPolicy

qos_profile = QoSProfile(
    depth=10,
    reliability=ReliabilityPolicy.RELIABLE,
    history=HistoryPolicy.KEEP_ALL
)

self.publisher = self.create_publisher(String, 'topic', qos_profile)
```

## Summary

Understanding Nodes, Topics, and Services forms the foundation of ROS 2 development. These concepts enable the creation of modular, distributed robotic systems where different components can communicate effectively while maintaining loose coupling and modularity.

In the next section, we'll explore how to connect Python agents to ROS 2 controllers using the rclpy library.