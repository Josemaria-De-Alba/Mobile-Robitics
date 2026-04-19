import rclpy 
from rclpy.node import Node 
from geometry_msgs.msg import Pose2D 
from geometry_msgs.msg import Twist
from std_msgs.msg import Float32, Bool
from rclpy import qos 
import numpy as np 

class GoToGoal(Node):
    def __init__(self):
        super().__init__('go_to_goal')

        # Maximo de Velocidadses
        self.MAX_V = 0.89  
        self.MAX_W = 9.36  

        # Ganancias
        self.kv = 2.5
        self.kw = 5.0
        # Estado Inicial/Actual
        self.current_x = 0.0
        self.current_y = 0.0
        self.current_theta = 0.0

        # Objetivo al cual llegar
        self.target_x = 0.0
        self.target_y = -1.0

        # Publicadores
        self.cmd_vel_pub = self.create_publisher(Twist, 'cmd_vel', 10)

        # Suscripciones
        self.create_subscription(Pose2D, 'pose', self.pose_clb, 10)

        # Timer
        self.timer = self.create_timer(0.05, self.control_loop)

    def pose_clb(self, msg):
        self.current_x = msg.x
        self.current_y = msg.y
        self.current_theta = msg.theta


    def control_loop(self):
        # Calculo de Error
        dx = self.target_x - self.current_x
        dy = self.target_y - self.current_y

        ed = np.hypot(dx, dy)

        desired_theta = np.arctan2(dy, dx)
        e_theta = desired_theta - self.current_theta

        # Correcion de Angulo
        e_theta = (e_theta + np.pi) % (2 * np.pi) - np.pi

        # Operaciones de Control
        v = self.kv * ed
        w = self.kw * e_theta

        # Asegurar que no se pase de velocidad
        v = np.clip(v, -self.MAX_V, self.MAX_V)
        w = np.clip(w, -self.MAX_W, self.MAX_W)

        # Que se detenga cuando llegue al punto correcto
        if ed < 0.05:
            self.publish_vel(0.0, 0.0)
            self.goal_active = False
            #self.status_pub.publish(Bool(data=True))
            self.get_logger().info("Objetivo alcanzado")
            return

        self.publish_vel(v, w)

    def publish_vel(self, linear, angular):
        msg = Twist()
        msg.linear.x = float(linear)
        msg.angular.z = float(angular)
        self.cmd_vel_pub.publish(msg)

def main(args=None):
    rclpy.init(args=args)
    rclpy.spin(GoToGoal())
    rclpy.shutdown()

if __name__ == '__main__':
    main()