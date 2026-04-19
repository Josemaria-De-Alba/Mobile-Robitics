import sys
if sys.prefix == '/usr':
    sys.real_prefix = sys.prefix
    sys.prefix = sys.exec_prefix = '/home/jos_a/ros2_ws/src/mobile_robotics/install/mobile_robotics'
