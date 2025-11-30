from collections import deque

import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32MultiArray, String
from geometry_msgs.msg import Pose2D

from .datacenter import is_free, grid_size


def bfs(start, goal):
    width, height = grid_size()
    q = deque([start])
    parent = {start: None}
    directions = [(1, 0), (-1, 0), (0, 1), (0, -1)]

    while q:
        x, y = q.popleft()
        if (x, y) == goal:
            break
        for dx, dy in directions:
            nx, ny = x + dx, y + dy
            if 0 <= nx < width and 0 <= ny < height and is_free(nx, ny):
                if (nx, ny) not in parent:
                    parent[(nx, ny)] = (x, y)
                    q.append((nx, ny))

    if goal not in parent:
        return []

    path = []
    cur = goal
    while cur is not None:
        path.append(cur)
        cur = parent[cur]
    path.reverse()
    return path


class PlannerNode(Node):
    def __init__(self):
        super().__init__('planner')

        self.gpu_sub = self.create_subscription(
            Float32MultiArray, 'gpu_temps', self.gpu_callback, 10
        )
        self.pose_sub = self.create_subscription(
            Pose2D, 'robot_pose', self.pose_callback, 10
        )
        self.cmd_pub = self.create_publisher(String, 'cmd_step', 10)

        self.robot_pos = None  
        self.gpus = []         
        self.current_goal = None
        self.current_path = []  

        self.timer = self.create_timer(0.5, self.step_towards_goal)
        self.get_logger().info('Planner node started')

    def pose_callback(self, msg: Pose2D):
        self.robot_pos = (int(round(msg.x)), int(round(msg.y)))
        self.get_logger().info(f'Received robot pose: {self.robot_pos}')

    def gpu_callback(self, msg: Float32MultiArray):
        data = msg.data
        gpus = []
        for i in range(0, len(data), 3):
            x = int(round(data[i]))
            y = int(round(data[i + 1]))
            temp = float(data[i + 2])
            gpus.append((x, y, temp))
        self.gpus = gpus
        self.get_logger().info(f'Received {len(self.gpus)} GPU temps: {self.gpus}')
        self.choose_goal_and_plan()

    def choose_goal_and_plan(self):
        hottest = max(self.gpus, key=lambda g: g[2])
        goal = (hottest[0], hottest[1])

        if goal == self.current_goal and self.current_path:
            self.get_logger().info('Goal unchanged, keeping current path')
            return

        self.get_logger().info(
            f'New goal (hottest GPU) at {goal} with temp {hottest[2]:.2f} °C'
        )
        path = bfs(self.robot_pos, goal)
        if not path:
            self.get_logger().warn('No path found to goal')
            self.current_goal = None
            self.current_path = []
            return

        self.current_goal = goal
        self.current_path = path[1:]
        self.get_logger().info(f'Planned path: {path}')

    def step_towards_goal(self):
        if self.robot_pos is None or not self.current_path:
            return
        next_cell = self.current_path[0]
        rx, ry = self.robot_pos
        nx, ny = next_cell
        dx, dy = nx - rx, ny - ry

        cmd = String()
        if dx == 1 and dy == 0:
            cmd.data = 'RIGHT'
        elif dx == -1 and dy == 0:
            cmd.data = 'LEFT'
        elif dx == 0 and dy == 1:
            cmd.data = 'DOWN'
        elif dx == 0 and dy == -1:
            cmd.data = 'UP'
        else:
            self.get_logger().warn('Robot off the planned path. Replanning.')
            self.choose_goal_and_plan()
            return

        self.cmd_pub.publish(cmd)
        self.get_logger().info(f'Sent step command: {cmd.data}')
        self.current_path.pop(0)
        if not self.current_path:
            self.get_logger().info(f'Reached goal {self.current_goal}')
            self.current_goal = None


def main(args=None):
    rclpy.init(args=args)
    node = PlannerNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
