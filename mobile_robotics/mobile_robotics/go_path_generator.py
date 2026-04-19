#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32, Bool
import numpy as np

class PathGenerator(Node):
    def __init__(self):
        super().__init__('go_path_generator')

        self.px_pub = self.create_publisher(Float32, '/px', 10)
        self.py_pub = self.create_publisher(Float32, '/py', 10)

        self.status_sub = self.create_subscription(Bool, '/status', self.status_cb, 10)

        # Lista de puntos
    

        #Puntos Cuadrados
        
        self.points = [
            [0.0, 0.0],
            [2.0, 0.0],
            [2.0, 2.0],
            [0.0, 2.0],
            [0.0, 0.0]
        ]
        

        #Ruta Arbitraria 1
        """
        self.points = [
            [0.0, 0.0],
            [0.5, 0.5],
            [0.0, -1.0],
            [-0.3, 0.2]
        ]
        """

        #Ruta Arbitraria 2
        """
        self.points = [
            [0.0, 0.0],
            [-0.5, 0.0],
            [0.2, 0.4],
            [0.3, -0.7]
        ]
        """

        #Checar error
        """
        self.points = [
            [0.0, 0.0],
            [1.2, 0.0]
        ]
        """
        

        # Checar si esta listo y si es el primer punto
        self.index = 0
        self.ready = True
        self.first = True 

        # Timer
        self.create_timer(1.0, self.publish_point) 

    # Checar que este listo
    def status_cb(self, msg):
        if msg.data:
            self.ready = True
            self.get_logger().info("Punto alcanzado, preparando siguiente...")

    def publish_point(self):
        # Una vez que este listo manda el siguiente punto
        if self.ready and self.index < len(self.points):
            p = self.points[self.index]

            # Publicacion de puntos
            self.px_pub.publish(Float32(data=float(p[0])))
            self.py_pub.publish(Float32(data=float(p[1])))

            self.get_logger().info(f"Enviando punto {self.index}: x={p[0]}, y={p[1]}")

            self.index += 1
            #Esperar a que ready sea verdad
            self.ready = False 
            self.first = False
        # Fin de ruta
        elif self.index >= len(self.points):
            self.get_logger().info("Ruta finalizada.")

def main(args=None):
    rclpy.init(args=args)
    rclpy.spin(PathGenerator())
    rclpy.shutdown()

if __name__ == '__main__':
    main()