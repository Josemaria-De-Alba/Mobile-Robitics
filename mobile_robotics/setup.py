from setuptools import find_packages, setup

package_name = 'mobile_robotics'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='jos_a',
    maintainer_email='jos_a@todo.todo',
    description='TODO: Package description',
    license='TODO: License declaration',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'test_node = mobile_robotics.test_node:main',
            'move_forward = mobile_robotics.move_forward:main',
            'move_forward_distance = mobile_robotics.move_forward_distance:main',
            'turn_angle = mobile_robotics.turn_angle:main',
            'turn_angle_choose = mobile_robotics.turn_angle_choose:main',
            'square_movement = mobile_robotics.square_movement:main',
            'path_generator = mobile_robotics.path_generator:main',
            'controler = mobile_robotics.controler:main',
            'odometry_node = mobile_robotics.odometry_node:main', 
            'go_to_goal = mobile_robotics.go_to_goal:main',
            'go_path_generator = mobile_robotics.go_path_generator:main', 
            'go_to_path = mobile_robotics.go_to_path:main'
        ],
    },
)
