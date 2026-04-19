#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist, Pose2D
from std_msgs.msg import Float32, Bool
import numpy as np

class PathController(Node):
    def __init__(self):
        super().__init__('go_to_path')

        # Maximo de Velocidadses
        self.MAX_V = 0.4  
        self.MAX_W = 5.0  

        # Ganancias
        self.kv = 1.0
        self.kw = 2.0

        # Estado Inicial/Actual
        self.current_x = 0.0
        self.current_y = 0.0
        self.current_theta = 0.0

        # Objetivo al cual llegar
        self.target_x = None
        self.target_y = None

        # Tolerancia
        self.dist_tol = 0.1


        #Publishers
        self.cmd_pub = self.create_publisher(Twist, '/cmd_vel', 10)
        self.status_pub = self.create_publisher(Bool, '/status', 10)
        #Subscripciones
        self.create_subscription(Pose2D, '/pose', self.pose_cb, 10)
        self.create_subscription(Float32, '/px', self.px_cb, 10)
        self.create_subscription(Float32, '/py', self.py_cb, 10)
        #Timer
        self.create_timer(0.1, self.control_loop)

    #Obtener datos de Pose
    def pose_cb(self, msg):
        self.x = msg.x
        self.y = msg.y
        self.theta = msg.theta

    #Obtener datos de punto al cual llegar
    def px_cb(self, msg):
        self.target_x = msg.data

    def py_cb(self, msg):
        self.target_y = msg.data

    def control_loop(self):
        # Esperar a tener ambos puntos
        if self.target_x is None or self.target_y is None:
            return

        # Calculo de Hypotenusa
        dx = self.target_x - self.x
        dy = self.target_y - self.y
        dist = np.hypot(dx, dy)

        # Checar que se llego al objetivo
        if dist < self.dist_tol:
            self.publish_vel(0.0, 0.0)
            self.get_logger().info(f"Objetivo x:{self.target_x} y:{self.target_y} alcanzado")
            
            # Borrar puntos para esperar
            self.target_x = None
            self.target_y = None
            
            # Avisar que se llego al punto
            msg_status = Bool()
            msg_status.data = True
            self.status_pub.publish(msg_status)
            return

        # Calculo de angulo
        target_theta = np.arctan2(dy, dx)
        e_theta = target_theta - self.theta
        e_theta = np.arctan2(np.sin(e_theta), np.cos(e_theta))

        # Si error de angulo es mucho, primero gira
        if abs(e_theta) > 0.5:
            v = 0.0
            w = self.kw * e_theta
        else:
            v = self.kv * dist
            w = self.kw * e_theta

        # Max velocidades
        v = np.clip(v, -self.MAX_V, self.MAX_V)
        w = np.clip(w, -self.MAX_W, self.MAX_W)

        self.publish_vel(v, w)

    def publish_vel(self, v, w):
        msg = Twist()
        msg.linear.x = float(v)
        msg.angular.z = float(w)
        self.cmd_pub.publish(msg)

def main(args=None):
    rclpy.init(args=args)
    rclpy.spin(PathController())
    rclpy.shutdown()

if __name__ == '__main__':
    main()