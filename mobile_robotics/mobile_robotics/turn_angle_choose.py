import rclpy 
from rclpy.node import Node 
from geometry_msgs.msg import Twist  
from std_msgs.msg import Float32 
 
class RotateAngleClass(Node): 
    def __init__(self): 
        super().__init__('rotate_angle') 
        self.start_time = self.get_clock().now() #Indicate the time when the robot starts moving.  
        self.state = "stop" #The robot will be initially stopped 
        self.angle_received = False 
        self.angle = 0.0   # Angle [rad]
        self.w = 0.5       # Desired angular speed [rad/s]
        self.t = 0.0       # Necessary time [s]
        
        # Init ROS Publisher
        self.cmd_vel_pub = self.create_publisher(Twist, "cmd_vel", 10) 
        
        # Init ROS Subscriber
        self.create_subscription(Float32, "angle", self.angle_cb, 10) 
        
        # Declare the ROS timer
        self.timer = self.create_timer(0.05, self.timer_callback) 
        self.vel = Twist() 
        self.get_logger().info("Node initialized!!!") 
     
    def angle_cb(self, msg): 
        self.angle = msg.data 
        self.angle_received = True 
        # Tiempo = ángulo / velocidad angular
        self.t = abs(self.angle) / self.w 
 
    def timer_callback(self): 
        
        if self.state == "stop": 
            self.vel.linear.x = 0.0 
            self.vel.angular.z = 0.0 
            self.cmd_vel_pub.publish(self.vel) 
            
            if self.angle_received: 
                self.angle_received = False 
                self.state = "rotate" 
                self.start_time = self.get_clock().now() 
                self.get_logger().info("Rotating") 
        
        elif self.state == "rotate": 
            # Dirección del giro
            if self.angle > 0:
                self.vel.angular.z = self.w
            else:
                self.vel.angular.z = -self.w
                
            self.vel.linear.x = 0.0 
            self.cmd_vel_pub.publish(self.vel) 
            
            if self.get_clock().now().nanoseconds - self.start_time.nanoseconds >= self.t*10**9: 
                self.state = "stop" 
                self.get_logger().info("Stopping rotation") 

def main(args=None): 
    rclpy.init(args=args) 
    m_p=RotateAngleClass() 
    rclpy.spin(m_p) 
    m_p.destroy_node() 
    rclpy.shutdown() 

     
if __name__ == '__main__': 
    main() 