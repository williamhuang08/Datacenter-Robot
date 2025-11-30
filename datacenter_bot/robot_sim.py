from copy import deepcopy

import rclpy
from rclpy.node import Node
from std_msgs.msg import String
from geometry_msgs.msg import Pose2D

from .datacenter import GRID, find_robot_start, is_free, grid_size, get_gpu_positions


class RobotSimNode(Node):
    def __init__(self):
        super().__init__('robot_sim')

        self.cmd_sub = self.create_subscription(
            String, 'cmd_step', self.cmd_callback, 10
        )
        self.pose_pub = self.create_publisher(Pose2D, 'robot_pose', 10)
        self.width, self.height = grid_size()
        self.x, self.y = find_robot_start()
        self.pose_timer = self.create_timer(0.5, self.publish_pose)

        self.print_grid()
        self.get_logger().info('RobotSim node started')

    def cmd_callback(self, msg: String):
        dx, dy = 0, 0
        if msg.data == 'UP':
            dy = -1
        elif msg.data == 'DOWN':
            dy = 1
        elif msg.data == 'LEFT':
            dx = -1
        elif msg.data == 'RIGHT':
            dx = 1
        else:
            return

        new_x = self.x + dx
        new_y = self.y + dy

        if is_free(new_x, new_y):
            self.x, self.y = new_x, new_y
            self.get_logger().info(f'Moved to ({self.x}, {self.y})')
        else:
            self.get_logger().info(f'Blocked at ({new_x}, {new_y})')

        self.print_grid()

    def publish_pose(self):
        pose = Pose2D()
        pose.x = float(self.x)
        pose.y = float(self.y)
        pose.theta = 0.0
        self.pose_pub.publish(pose)

    def print_grid(self):
        grid_chars = [list(row) for row in GRID]

        for y, row in enumerate(grid_chars):
            for x, c in enumerate(row):
                if c == 'R':
                    grid_chars[y][x] = ' '

        for gx, gy in get_gpu_positions():
            if grid_chars[gy][gx] == ' ':
                grid_chars[gy][gx] = 'G'

        grid_chars[self.y][self.x] = 'R'

        s = "\n".join("".join(row) for row in grid_chars)
        print("\nCurrent datacenter map:")
        print(s)
        print()


def main(args=None):
    rclpy.init(args=args)
    node = RobotSimNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()
