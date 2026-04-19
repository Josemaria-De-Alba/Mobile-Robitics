import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from std_msgs.msg import Float32, Bool
import numpy as np

class PathController(Node):
    def __init__(self):
        super().__init__('path_controller')

        # LÍMITES
        self.MAX_V = 0.89  
        self.MAX_W = 9.36  

        self.index = 0.0

        self.state = 'wait'
        self.current_x, self.current_y, self.current_yaw = 0.0, 0.0, 0.0
        self.target_x, self.target_y, self.target_yaw = 0.0, 0.0, 0.0
        
        self.cmd_vel_pub = self.create_publisher(Twist, 'cmd_vel', 10)
        self.status_pub = self.create_publisher(Bool, '/status', 10)

        # Suscripciones
        self.create_subscription(Float32, '/px', lambda m: setattr(self, 'target_x', m.data), 10)
        self.create_subscription(Float32, '/py', lambda m: setattr(self, 'target_y', m.data), 10)
        self.create_subscription(Float32, '/pangle', lambda m: setattr(self, 'target_yaw', m.data), 10)
        self.create_subscription(Float32, '/segment_time', self.time_trigger_cb, 10)

        self.timer = self.create_timer(0.05, self.control_loop)

    def time_trigger_cb(self, msg):
        if self.state != 'wait': return

        t_half = msg.data / 2.0

        # --- LÓGICA DE GIRO (Solución a reversa) ---
        # Calculamos la diferencia de ángulo
        angle_diff = self.target_yaw - self.current_yaw
        # NORMALIZACIÓN: Hace que siempre gire por el lado más corto (evita giros de 300°)
        angle_diff = (angle_diff + np.pi) % (2 * np.pi) - np.pi
        
        self.w = angle_diff / t_half
        if abs(self.w) > self.MAX_W:
            self.w = np.sign(self.w) * self.MAX_W
            self.t_rotate = abs(angle_diff) / self.MAX_W
        else:
            self.t_rotate = t_half

        # --- LÓGICA DE TRASLACIÓN ---
        dist = np.hypot(self.target_x - self.current_x, self.target_y - self.current_y)
        self.v = dist / t_half
        if self.v > self.MAX_V:
            self.v = self.MAX_V
            self.t_move = dist / self.MAX_V
        else:
            self.t_move = t_half

        self.start_time = self.get_clock().now()
        self.state = 'rotating'
        self.get_logger().info(f"Iniciando: Giro {angle_diff:.2f} rad, Avance {dist:.2f} m")

    def control_loop(self):
        if self.state == 'wait':
            self.publish_vel(0.0, 0.0)
            return

        elapsed = (self.get_clock().now().nanoseconds - self.start_time.nanoseconds) * 1e-9

        if self.state == 'rotating':
            if elapsed < self.t_rotate - (self.t_rotate * 0.05 * self.index):
                self.publish_vel(0.0, self.w)
            else:
                self.current_yaw = self.target_yaw # Asumimos que terminó de girar
                self.state = 'moving'
                self.start_time = self.get_clock().now()
        
        elif self.state == 'moving':
            if elapsed < self.t_move - (self.t_move * 0.05 * self.index):
                self.publish_vel(self.v, 0.0)
            else:
                self.current_x, self.current_y = self.target_x, self.target_y
                self.state = 'wait'
                self.status_pub.publish(Bool(data=True))
                self.get_logger().info("Punto completado con éxito.")
                self.index =+ 1

    def publish_vel(self, linear, angular):
        msg = Twist()
        msg.linear.x = float(linear)
        msg.angular.z = float(angular)
        self.cmd_vel_pub.publish(msg)

def main(args=None):
    rclpy.init(args=args)
    rclpy.spin(PathController())
    rclpy.shutdown()

if __name__ == '__main__': 
    main()