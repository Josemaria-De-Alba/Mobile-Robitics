import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32, Bool
import numpy as np

class PathGenerator(Node):
    def __init__(self):
        super().__init__('path_generator')
        self.px_pub = self.create_publisher(Float32, '/px', 10)
        self.py_pub = self.create_publisher(Float32, '/py', 10)
        self.pangle_pub = self.create_publisher(Float32, '/pangle', 10)
        self.status_sub = self.create_subscription(Bool, '/status', self.status_cb, 10)

        # Ruta de puntos
        self.points = [[0.0, 0.0], [1.0, 1.0], [-0.5, 0.5], [-0.75, -0.77], [0.5, 0.0]]
        self.index = 0
        self.ready_for_next = True
        self.create_timer(1.0, self.publish_next_coords)

    def status_cb(self, msg):
        if msg.data:
            self.ready_for_next = True
            self.get_logger().info(f"Punto {self.index-1} alcanzado. Esperando tiempo en terminal...")

    def publish_next_coords(self):
        if self.ready_for_next and self.index < len(self.points):
            p = self.points[self.index]
            # Posicion anterior para calcular hacia dónde mirar
            prev_p = self.points[self.index-1] if self.index > 0 else [0.0, 0.0]
            
            dx = p[0] - prev_p[0]
            dy = p[1] - prev_p[1]
            # Angulo absoluto al que debe quedar mirando
            target_angle = np.arctan2(dy, dx)
            
            self.px_pub.publish(Float32(data=float(p[0])))
            self.py_pub.publish(Float32(data=float(p[1])))
            self.pangle_pub.publish(Float32(data=float(target_angle)))
            
            self.get_logger().info(f"Punto {self.index} listo (x:{p[0]}, y:{p[1]}). Mande tiempo a /segment_time")
            self.index += 1
            self.ready_for_next = False

def main(args=None):
    rclpy.init(args=args)
    rclpy.spin(PathGenerator())
    rclpy.shutdown()

if __name__ == '__main__': 
    main()