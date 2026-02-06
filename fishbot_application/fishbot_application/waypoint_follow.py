from geometry_msgs.msg import PoseStamped
from nav2_simple_commander.robot_navigator import BasicNavigator
import rclpy

def main():
    rclpy.init()

    nav = BasicNavigator()
    nav.waitUntilNav2Active()
    go_poses = []

    go_pose = PoseStamped()
    go_pose.header.frame_id = 'map'
    go_pose.header.stamp = nav.get_clock().now().to_msg()
    go_pose.pose.position.x = 2.0
    go_pose.pose.position.y = 1.0
    go_pose.pose.orientation.w = 1.0
    go_poses.append(go_pose)

    go_pose1 = PoseStamped()
    go_pose1.header.frame_id = 'map'
    go_pose1.header.stamp = nav.get_clock().now().to_msg()
    go_pose1.pose.position.x = 0.0
    go_pose1.pose.position.y = 1.0
    go_pose1.pose.orientation.w = 1.0
    go_poses.append(go_pose1)

    go_pose2 = PoseStamped()
    go_pose2.header.frame_id = 'map'
    go_pose2.header.stamp = nav.get_clock().now().to_msg()
    go_pose2.pose.position.x = 0.0
    go_pose2.pose.position.y = 0.0
    go_pose2.pose.orientation.w = 1.0
    go_poses.append(go_pose2)

    nav.followWaypoints(go_poses)

    while not nav.isTaskComplete():
        feedback = nav.getFeedback()
        nav.get_logger().info(f'路店编号{feedback.current_waypoint}')

    result = nav.getResult()
    nav.get_logger().info(f'导航结果: {result}')
    # rclpy.spin(nav)
    # rclpy.shutdown()