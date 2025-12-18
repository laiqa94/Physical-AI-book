---
sidebar_position: 4
---

# URDF Explanation for Humanoid Robots

## Introduction to URDF

URDF (Unified Robot Description Format) is an XML-based format used in ROS to describe robots. It defines the physical and visual properties of a robot, including its links (rigid parts), joints (connections between links), and other properties like inertial parameters, visual appearance, and collision properties.

For humanoid robots, URDF is essential for:
- Defining the robot's kinematic structure
- Simulating the robot in Gazebo and other simulators
- Performing kinematic analysis and motion planning
- Generating visual representations for RViz

## URDF Structure for Humanoid Robots

### Basic URDF Components

A humanoid robot URDF typically contains the following components:

```xml
<?xml version="1.0"?>
<robot name="humanoid_robot">
  <!-- Links define rigid parts of the robot -->
  <link name="base_link">
    <visual>
      <geometry>
        <box size="0.5 0.2 0.2"/>
      </geometry>
      <material name="blue">
        <color rgba="0 0 0.8 1"/>
      </material>
    </visual>
    <collision>
      <geometry>
        <box size="0.5 0.2 0.2"/>
      </geometry>
    </collision>
    <inertial>
      <mass value="1.0"/>
      <inertia ixx="0.1" ixy="0" ixz="0" iyy="0.1" iyz="0" izz="0.1"/>
    </inertial>
  </link>

  <!-- Joints connect links together -->
  <joint name="base_to_torso" type="fixed">
    <parent link="base_link"/>
    <child link="torso"/>
    <origin xyz="0 0 0.3"/>
  </joint>

  <link name="torso">
    <!-- torso link definition -->
  </link>
</robot>
```

### Humanoid Robot Anatomy in URDF

A typical humanoid robot consists of these main parts:

1. **Torso**: The central body containing the main computer and power systems
2. **Head**: Contains cameras, sensors, and processing units
3. **Arms**: With shoulders, elbows, wrists, and hands
4. **Legs**: With hips, knees, ankles, and feet
5. **Joints**: Connecting all parts with specific degrees of freedom

## Detailed URDF Example: Simple Humanoid Robot

Here's a more complete example of a simple humanoid robot:

```xml
<?xml version="1.0"?>
<robot name="simple_humanoid">
  <!-- Materials -->
  <material name="black">
    <color rgba="0.0 0.0 0.0 1.0"/>
  </material>
  <material name="blue">
    <color rgba="0.0 0.0 0.8 1.0"/>
  </material>
  <material name="green">
    <color rgba="0.0 0.8 0.0 1.0"/>
  </material>
  <material name="grey">
    <color rgba="0.2 0.2 0.2 1.0"/>
  </material>
  <material name="orange">
    <color rgba="1.0 0.423529411765 0.0392156862745 1.0"/>
  </material>
  <material name="brown">
    <color rgba="0.870588235294 0.811764705882 0.764705882353 1.0"/>
  </material>
  <material name="red">
    <color rgba="0.8 0.0 0.0 1.0"/>
  </material>
  <material name="white">
    <color rgba="1.0 1.0 1.0 1.0"/>
  </material>

  <!-- Base link -->
  <link name="base_link">
    <inertial>
      <mass value="10.0"/>
      <origin xyz="0 0 0.1"/>
      <inertia ixx="0.4" ixy="0.0" ixz="0.0" iyy="0.4" iyz="0.0" izz="0.2"/>
    </inertial>
    <visual>
      <origin xyz="0 0 0.1"/>
      <geometry>
        <box size="0.5 0.5 0.2"/>
      </geometry>
      <material name="blue"/>
    </visual>
    <collision>
      <origin xyz="0 0 0.1"/>
      <geometry>
        <box size="0.5 0.5 0.2"/>
      </geometry>
    </collision>
  </link>

  <!-- Torso -->
  <link name="torso">
    <inertial>
      <mass value="8.0"/>
      <origin xyz="0 0 0.3"/>
      <inertia ixx="0.3" ixy="0.0" ixz="0.0" iyy="0.3" iyz="0.0" izz="0.15"/>
    </inertial>
    <visual>
      <origin xyz="0 0 0.3"/>
      <geometry>
        <box size="0.3 0.3 0.6"/>
      </geometry>
      <material name="grey"/>
    </visual>
    <collision>
      <origin xyz="0 0 0.3"/>
      <geometry>
        <box size="0.3 0.3 0.6"/>
      </geometry>
    </collision>
  </link>

  <!-- Head -->
  <link name="head">
    <inertial>
      <mass value="2.0"/>
      <origin xyz="0 0 0.1"/>
      <inertia ixx="0.01" ixy="0.0" ixz="0.0" iyy="0.01" iyz="0.0" izz="0.01"/>
    </inertial>
    <visual>
      <origin xyz="0 0 0.1"/>
      <geometry>
        <sphere radius="0.15"/>
      </geometry>
      <material name="white"/>
    </visual>
    <collision>
      <origin xyz="0 0 0.1"/>
      <geometry>
        <sphere radius="0.15"/>
      </geometry>
    </collision>
  </link>

  <!-- Left Arm -->
  <link name="left_upper_arm">
    <inertial>
      <mass value="1.5"/>
      <origin xyz="0 0 -0.15"/>
      <inertia ixx="0.01" ixy="0.0" ixz="0.0" iyy="0.01" iyz="0.0" izz="0.005"/>
    </inertial>
    <visual>
      <origin xyz="0 0 -0.15"/>
      <geometry>
        <cylinder length="0.3" radius="0.05"/>
      </geometry>
      <material name="orange"/>
    </visual>
    <collision>
      <origin xyz="0 0 -0.15"/>
      <geometry>
        <cylinder length="0.3" radius="0.05"/>
      </geometry>
    </collision>
  </link>

  <link name="left_lower_arm">
    <inertial>
      <mass value="1.0"/>
      <origin xyz="0 0 -0.12"/>
      <inertia ixx="0.005" ixy="0.0" ixz="0.0" iyy="0.005" iyz="0.0" izz="0.003"/>
    </inertial>
    <visual>
      <origin xyz="0 0 -0.12"/>
      <geometry>
        <cylinder length="0.24" radius="0.04"/>
      </geometry>
      <material name="orange"/>
    </visual>
    <collision>
      <origin xyz="0 0 -0.12"/>
      <geometry>
        <cylinder length="0.24" radius="0.04"/>
      </geometry>
    </collision>
  </link>

  <!-- Left Leg -->
  <link name="left_upper_leg">
    <inertial>
      <mass value="2.0"/>
      <origin xyz="0 0 -0.2"/>
      <inertia ixx="0.02" ixy="0.0" ixz="0.0" iyy="0.02" iyz="0.0" izz="0.01"/>
    </inertial>
    <visual>
      <origin xyz="0 0 -0.2"/>
      <geometry>
        <cylinder length="0.4" radius="0.06"/>
      </geometry>
      <material name="red"/>
    </visual>
    <collision>
      <origin xyz="0 0 -0.2"/>
      <geometry>
        <cylinder length="0.4" radius="0.06"/>
      </geometry>
    </collision>
  </link>

  <link name="left_lower_leg">
    <inertial>
      <mass value="1.5"/>
      <origin xyz="0 0 -0.2"/>
      <inertia ixx="0.01" ixy="0.0" ixz="0.0" iyy="0.01" iyz="0.0" izz="0.007"/>
    </inertial>
    <visual>
      <origin xyz="0 0 -0.2"/>
      <geometry>
        <cylinder length="0.4" radius="0.05"/>
      </geometry>
      <material name="red"/>
    </visual>
    <collision>
      <origin xyz="0 0 -0.2"/>
      <geometry>
        <cylinder length="0.4" radius="0.05"/>
      </geometry>
    </collision>
  </link>

  <link name="left_foot">
    <inertial>
      <mass value="0.8"/>
      <origin xyz="0.05 0 -0.05"/>
      <inertia ixx="0.002" ixy="0.0" ixz="0.0" iyy="0.003" iyz="0.0" izz="0.002"/>
    </inertial>
    <visual>
      <origin xyz="0.05 0 -0.05"/>
      <geometry>
        <box size="0.15 0.1 0.05"/>
      </geometry>
      <material name="black"/>
    </visual>
    <collision>
      <origin xyz="0.05 0 -0.05"/>
      <geometry>
        <box size="0.15 0.1 0.05"/>
      </geometry>
    </collision>
  </link>

  <!-- Joints connecting the links -->
  <joint name="base_to_torso" type="fixed">
    <parent link="base_link"/>
    <child link="torso"/>
    <origin xyz="0 0 0.2"/>
  </joint>

  <joint name="torso_to_head" type="revolute">
    <parent link="torso"/>
    <child link="head"/>
    <origin xyz="0 0 0.6"/>
    <axis xyz="0 1 0"/>
    <limit lower="-1.57" upper="1.57" effort="100" velocity="1"/>
  </joint>

  <!-- Left Arm Joints -->
  <joint name="torso_to_left_upper_arm" type="revolute">
    <parent link="torso"/>
    <child link="left_upper_arm"/>
    <origin xyz="0.2 0 0.4"/>
    <axis xyz="0 0 1"/>
    <limit lower="-1.57" upper="1.57" effort="100" velocity="1"/>
  </joint>

  <joint name="left_upper_arm_to_lower_arm" type="revolute">
    <parent link="left_upper_arm"/>
    <child link="left_lower_arm"/>
    <origin xyz="0 0 -0.3"/>
    <axis xyz="0 1 0"/>
    <limit lower="-1.57" upper="1.57" effort="100" velocity="1"/>
  </joint>

  <!-- Left Leg Joints -->
  <joint name="base_to_left_upper_leg" type="revolute">
    <parent link="base_link"/>
    <child link="left_upper_leg"/>
    <origin xyz="0 0.1 -0.1"/>
    <axis xyz="0 0 1"/>
    <limit lower="-1.57" upper="1.57" effort="100" velocity="1"/>
  </joint>

  <joint name="left_upper_leg_to_lower_leg" type="revolute">
    <parent link="left_upper_leg"/>
    <child link="left_lower_leg"/>
    <origin xyz="0 0 -0.4"/>
    <axis xyz="0 0 1"/>
    <limit lower="-1.57" upper="1.57" effort="100" velocity="1"/>
  </joint>

  <joint name="left_lower_leg_to_foot" type="fixed">
    <parent link="left_lower_leg"/>
    <child link="left_foot"/>
    <origin xyz="0 0 -0.4"/>
  </joint>

  <!-- Additional joints for right side would follow similar pattern -->
  <!-- (Right arm and leg joints omitted for brevity) -->

  <!-- Transmission elements for ROS control -->
  <transmission name="trans_left_upper_arm">
    <type>transmission_interface/SimpleTransmission</type>
    <joint name="torso_to_left_upper_arm">
      <hardwareInterface>PositionJointInterface</hardwareInterface>
    </joint>
    <actuator name="motor_left_upper_arm">
      <hardwareInterface>PositionJointInterface</hardwareInterface>
      <mechanicalReduction>1</mechanicalReduction>
    </actuator>
  </transmission>

  <transmission name="trans_left_elbow">
    <type>transmission_interface/SimpleTransmission</type>
    <joint name="left_upper_arm_to_lower_arm">
      <hardwareInterface>PositionJointInterface</hardwareInterface>
    </joint>
    <actuator name="motor_left_elbow">
      <hardwareInterface>PositionJointInterface</hardwareInterface>
      <mechanicalReduction>1</mechanicalReduction>
    </actuator>
  </transmission>

  <!-- Gazebo-specific elements -->
  <gazebo reference="base_link">
    <material>Gazebo/Blue</material>
  </gazebo>

  <gazebo reference="torso">
    <material>Gazebo/Grey</material>
  </gazebo>

  <gazebo reference="head">
    <material>Gazebo/White</material>
  </gazebo>

  <gazebo>
    <plugin name="gazebo_ros_control" filename="libgazebo_ros_control.so">
      <robotNamespace>/simple_humanoid</robotNamespace>
    </plugin>
  </gazebo>
</robot>
```

## URDF Elements Explained

### Links

Links represent rigid bodies in the robot. Each link has:

- **Visual**: How the link appears in simulation and visualization
- **Collision**: How the link interacts physically with the environment
- **Inertial**: Physical properties for dynamics simulation

### Joints

Joints connect links and define their relative motion. Joint types include:

- **Fixed**: No relative motion between links
- **Revolute**: Rotational motion around an axis
- **Continuous**: Revolute joint without limits
- **Prismatic**: Linear motion along an axis
- **Floating**: 6 degrees of freedom
- **Planar**: Motion on a plane

### Joint Properties

- **Parent/Child**: Links that the joint connects
- **Origin**: Position and orientation of the joint
- **Axis**: Axis of motion for revolute/prismatic joints
- **Limits**: Range of motion and physical constraints
- **Dynamics**: Damping and friction parameters

## Advanced URDF Features for Humanoid Robots

### 1. Transmission Elements

For ROS control integration:

```xml
<transmission name="trans_joint_name">
  <type>transmission_interface/SimpleTransmission</type>
  <joint name="joint_name">
    <hardwareInterface>PositionJointInterface</hardwareInterface>
  </joint>
  <actuator name="motor_name">
    <hardwareInterface>PositionJointInterface</hardwareInterface>
    <mechanicalReduction>1</mechanicalReduction>
  </actuator>
</transmission>
```

### 2. Gazebo-Specific Elements

For simulation in Gazebo:

```xml
<gazebo reference="link_name">
  <material>Gazebo/Color</material>
  <mu1>0.2</mu1>
  <mu2>0.2</mu2>
</gazebo>

<gazebo>
  <plugin name="gazebo_ros_control" filename="libgazebo_ros_control.so">
    <robotNamespace>/robot_name</robotNamespace>
  </plugin>
</gazebo>
```

### 3. Xacro for Complex Robots

For complex humanoid robots, Xacro (XML Macros) helps manage complexity:

```xml
<?xml version="1.0"?>
<robot xmlns:xacro="http://www.ros.org/wiki/xacro" name="humanoid_xacro">

  <!-- Define properties -->
  <xacro:property name="M_PI" value="3.1415926535897931" />

  <!-- Macro for creating a simple joint -->
  <xacro:macro name="simple_joint" params="name type parent child axis xyz">
    <joint name="${name}" type="${type}">
      <parent link="${parent}"/>
      <child link="${child}"/>
      <axis xyz="${axis}"/>
      <origin xyz="${xyz}"/>
      <limit lower="-${M_PI/2}" upper="${M_PI/2}" effort="100" velocity="1"/>
    </joint>
  </xacro:macro>

  <!-- Use the macro -->
  <xacro:simple_joint name="head_joint" type="revolute"
                      parent="torso" child="head"
                      axis="0 1 0" xyz="0 0 0.6"/>

</robot>
```

## Validation and Testing URDF

### 1. Check for Errors

```bash
# Check if URDF is well-formed
check_urdf /path/to/robot.urdf

# Parse and display robot structure
urdf_to_graphiz /path/to/robot.urdf
```

### 2. Visualize in RViz

```bash
# Launch RViz with robot model
roslaunch urdf_tutorial display.launch model:=/path/to/robot.urdf
```

### 3. Test in Gazebo

```bash
# Spawn robot in Gazebo
ros2 run gazebo_ros spawn_entity.py -file /path/to/robot.urdf -entity robot_name
```

## Best Practices for Humanoid Robot URDF

1. **Start Simple**: Begin with a basic skeleton and add complexity gradually
2. **Use Realistic Inertial Values**: Accurate inertial properties are crucial for simulation
3. **Proper Scaling**: Ensure all dimensions are realistic
4. **Joint Limits**: Set appropriate limits to prevent damage in simulation
5. **Consistent Naming**: Use clear, consistent naming conventions
6. **Documentation**: Comment complex URDF files for future maintenance
7. **Validation**: Regularly validate URDF files for errors

## Summary

URDF is fundamental to humanoid robotics in ROS, defining the robot's physical structure, kinematic properties, and visual representation. For humanoid robots, proper URDF definition is essential for:

- Simulation in Gazebo
- Visualization in RViz
- Kinematic analysis and motion planning
- Control system integration
- Collision detection and physics simulation

Understanding URDF structure and best practices enables the creation of realistic and functional humanoid robot models that can be effectively used in both simulation and real-world applications.