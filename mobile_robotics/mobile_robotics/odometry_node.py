#!/usr/bin/env python3 
import rclpy 
from rclpy.node import Node 
from geometry_msgs.msg import Pose2D 
from std_msgs.msg import Float32 
from rclpy import qos 
import numpy as np 
 
class Odometry(Node):  

    def __init__(self):  
        super().__init__('odometry_node') 

        self.pub_pose = self.create_publisher(Pose2D, 'pose', 10)  

        self.create_subscription(Float32, "VelocityEncR", self.wr_cb, qos.qos_profile_sensor_data)  
        self.create_subscription(Float32, "VelocityEncL", self.wl_cb, qos.qos_profile_sensor_data)  
        self.r=0.05 
        self.L=0.19 
        self.wl = 0.0  
        self.wr = 0.0  
        self.x = 0.0  
        self.y = 0.0  
        self.theta = 0.0  

        self.v = 0.0  
        self.w = 0.0  

        self.first = True

        self.robot_pose = Pose2D() 

        # Tiempo previo
        self.prev_time = self.get_clock().now()

        timer_period = 0.05 
        self.create_timer(timer_period, self.main_timer_cb) 

        self.get_logger().info("Node initialized!!") 

    def run(self):
        if self.first:
            self.start_time = self.get_clock().now()
            self.last_time = self.start_time
            self.current_time = self.start_time
            self.first = False
            return
 
    def main_timer_cb(self): 

        # Calculo del tiempo
        current_time = self.get_clock().now()
        dt = (current_time - self.prev_time).nanoseconds / 10 ** 9
        self.prev_time = current_time

        # Calculo velocidad
        self.v = (self.r / 2) * (self.wr + self.wl)
        self.w = (self.r / self.L) * (self.wr - self.wl)

        # Calculo posicion
        self.x = self.x + (self.v * np.cos(self.theta) * dt)
        self.y = self.y + (self.v * np.sin(self.theta) * dt)
        self.theta = self.theta + (self.w * dt)

        # Correcion angulo
        self.theta = np.arctan2(np.sin(self.theta),np.cos(self.theta))

        self.get_logger().info(f"Posicion x: {self.x}") 
        self.get_logger().info(f"Posicion y: {self.y}")
        self.get_logger().info(f"Angulo: {self.theta}")

        self.get_logger().info(f"Velocidad Linear: {self.v}") 
        self.get_logger().info(f"Velocidad Angular: {self.w}")

        # Publicacion de datos
        self.robot_pose.x = float(self.x)
        self.robot_pose.y = float(self.y)
        self.robot_pose.theta = float(self.theta)
        self.pub_pose.publish(self.robot_pose)

        print("---------------------------------")
 
    def wl_cb(self, wl):  
        self.wl = wl.data 
         
    def wr_cb(self, wr):  
        self.wr = wr.data 
 
def main(args=None): 
    rclpy.init(args=args) 
    my_node=Odometry() 
    rclpy.spin(my_node) 
    my_node.destroy_node() 
    rclpy.shutdown() 
     
if __name__ == '__main__': 
    main()