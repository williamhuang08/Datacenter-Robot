import random
import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32MultiArray
from .datacenter import get_gpu_positions


class GpuSensorNode(Node):
    def __init__(self):
        super().__init__('gpu_sensor')
        self.pub = self.create_publisher(Float32MultiArray, 'gpu_temps', 10) # buffer of 10 messages
        self.positions = get_gpu_positions()
        self.timer = self.create_timer(1.0, self.publish_temps) # calls publish temps every sec
        self.get_logger().info('GpuSensor node started')

    def publish_temps(self):
        msg = Float32MultiArray()
        data = []
        for (x, y) in self.positions:
            base = 50.0 + 10.0 * (x + y)  
            temp = base + random.uniform(-10.0, 10.0)
            data.extend([float(x), float(y), float(temp)])
        msg.data = data
        self.pub.publish(msg)
        self.get_logger().info(f'Published GPU temps: {msg.data}')


def main(args=None):
    rclpy.init(args=args)
    node = GpuSensorNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
