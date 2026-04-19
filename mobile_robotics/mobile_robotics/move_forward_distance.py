import rclpy 
from rclpy.node import Node 
from geometry_msgs.msg import Twist  
from std_msgs.msg import Float32 
 
class MoveForwardClass(Node): 
    def __init__(self): 
        super().__init__('move_forward_distance') #Init the node with the name "move_forward" 
        # Declare necessary variables 
        self.start_time = self.get_clock().now() #Indicate the time when the robot starts moving.  
        self.state = "stop" #The robot will be initially stopped 
        self.distance_received = False 
        self.d = 0 #Distance [m]  
        self.v = 0.3 # Desired linear speed [m/s] 
        self.t = 0.0 # Necessary time  [s] 
        # Init ROS publisher 
        self.cmd_vel_pub = self.create_publisher(Twist, "cmd_vel", 10) 
        # Init ROS subscriber 
        self.create_subscription(Float32, "distance", self.distance_cb, 10) 
        # Declare the ROS timer 
        timer_period = 0.05 #Time in seconds to call the timer_callback function 
        self.timer = self.create_timer(timer_period, self.timer_callback) 
        self.get_logger().info("Node initialized!!!") 
        self.vel = Twist() 
     
    def distance_cb(self, distance_msg): 
        self.d = distance_msg.data 
        self.distance_received = True 
        self.t = self.d/self.v 
 
     
    def timer_callback(self): 
         
        if self.state == "stop": 
            self.vel.linear.x = 0.0 # m/s 
            self.vel.angular.z = 0.0 # rad/s 
            self.cmd_vel_pub.publish(self.vel) #publish the message 
            if self.distance_received: 
                self.distance_received = False 
                self.state = "move_linear" #Change the state to move forward 
                self.start_time = self.get_clock().now() #Update the time when the robot started moving 
                self.get_logger().info("Moving linear") 
     
        elif self.state == "move_linear": 
            self.vel.linear.x = self.v # m/s 
            self.vel.angular.z = 0.0 # rad/s 
            self.cmd_vel_pub.publish(self.vel) #publish the message 
            if self.get_clock().now().nanoseconds - self.start_time.nanoseconds >= self.t*10**9: 
                self.state = "stop" #Change the state to stop 
                self.get_logger().info("Stopping") 
         


def main(args=None): 
    rclpy.init(args=args) 
    m_p=MoveForwardClass() 
    rclpy.spin(m_p) 
    m_p.destroy_node() 
    rclpy.shutdown() 
     
if __name__ == '__main__': 
    main() 