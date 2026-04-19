import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist

class SquareMovement(Node):

    def __init__(self):
        super().__init__('square_movement')

        # Movement Parameters
        self.forward_time = 10.25   # Move Forward Time
        self.turn_time = 1.0    # Turn Time
        
        self.state = "forward"
        self.side_count = 0
        self.start_time = self.get_clock().now()

        # Publisher
        self.cmd_vel_pub = self.create_publisher(Twist, "cmd_vel", 10) 

        # Timer
        timer_period = 0.05 #Time in seconds to call the timer_callback function 
        self.timer = self.create_timer(timer_period, self.timer_callback) 

        self.vel = Twist()
        self.get_logger().info("Dibujando un cuadrado...")

    def timer_callback(self):
        current_time = self.get_clock().now().nanoseconds

        # Move Forwrd
        if self.state == "forward":
            self.vel.linear.x = 0.2
            self.vel.angular.z = 0.0
            self.cmd_vel_pub.publish(self.vel)

            if self.get_clock().now().nanoseconds - self.start_time.nanoseconds >= self.forward_time*10**9: 
                self.state = "turn"
                self.start_time = self.get_clock().now()
                self.get_logger().info(f"Lado {self.side_count + 1} completado, girando...")

        # Turn
        elif self.state == "turn":
            self.vel.linear.x = 0.0
            self.vel.angular.z = 1.57 + (self.side_count * 0.07) # Angular Velocity
            if self.vel.angular.z >= 1.68:
                self.vel.angular.z = 1.68
                        
            # Velociad Inversa            
            #self.vel.angular.z = -1.57 - (self.side_count * 0.07) # Angular Velocity
            #if self.vel.angular.z <= -1.46:
            #    self.vel.angular.z = -1.46

            self.cmd_vel_pub.publish(self.vel)

            if self.get_clock().now().nanoseconds - self.start_time.nanoseconds >= self.turn_time*10**9: 

                self.side_count += 1

                if self.side_count >= 5:
                    self.state = "stop"
                    self.get_logger().info("Cuadrado completado!")
                else:
                    self.state = "forward"
                    self.start_time = self.get_clock().now()

        # Stop
        elif self.state == "stop":
            self.vel.linear.x = 0.0
            self.vel.angular.z = 0.0
            self.cmd_vel_pub.publish(self.vel)


def main(args=None):
    rclpy.init(args=args)
    node = SquareMovement()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()