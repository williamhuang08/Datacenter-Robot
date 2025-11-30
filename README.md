# Data Center GPU Temperature Controller

In this project, I simulate a data center robot whose job is to regulate the temperature of GPUs in the data center. To do so, I build a toy data center with 3 GPUs, obstacles, and one robot. Then, I use ROS2 to simulate the sensor of each of the GPUs as each sensor publishes its temperature to the planner every second. Similarily, I simulate the robot in ROS2 as well, which publishes its location to the planner every 0.5s. Then, the planner subscribes to these messages, determines the current goal location (the GPU with the highest temperature) and the current robot location, and then formulates a plan to reach the goal location (using BFS). Then, the robot will take a step in the direction (every 0.5s).

Future extensions of this project can include enlarging the data center size, increasing the number of robots (enabling multi-agent planning), and using more advanced planning algorithms (A*, etc.).

To run this code, first download ROS2. Then, run each command in separate terminals.

```
ros2 run datacenter_bot gpu_sensor
ros2 run datacenter_bot robot_sim
ros2 run datacenter_bot planner
```
