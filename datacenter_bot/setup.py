from setuptools import setup

package_name = 'datacenter_bot'

setup(
    name=package_name,
    version='0.0.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='william',
    maintainer_email='you@example.com',
    description='Datacenter bot demo',
    license='TODO',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'gpu_sensor = datacenter_bot.gpu_sensor:main',
            'robot_sim  = datacenter_bot.robot_sim:main',
            'planner    = datacenter_bot.planner:main',
            # optional: if datacenter.py has a main() you want to run:
            # 'datacenter = datacenter_bot.datacenter:main',
        ],
    },
)
