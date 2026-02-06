from geometry_msgs.msg import PoseStamped, Pose
from nav2_simple_commander.robot_navigator import BasicNavigator,TaskResult
import rclpy
from rclpy.node import Node
from tf2_ros import TransformListener, Buffer
from tf_transformations import euler_from_quaternion, quaternion_from_euler
from autopartol_interfaces.srv import SpeechText
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
import cv2


class PartolNode(BasicNavigator):
    def __init__(self, node_name="partol_node"):
        super().__init__(node_name)
        self.declare_parameter('init_point',[0.0, 0.0, 0.0])
        self.declare_parameter('target_points',[0.0, 0.0, 0.0, 1.0, 1.0, 1.57])
        self.declare_parameter('image_save_path','')
        self.init_point = self.get_parameter('init_point').value
        self.target_points = self.get_parameter('target_points').value
        self.image_save_path = self.get_parameter('image_save_path').value
        self.buffer = Buffer()
        self.listener = TransformListener(self.buffer, self)
        self.speech_client = self.create_client(SpeechText, 'speech_text')
        self.cv_bridge = CvBridge()
        self.lasted_image = None
        self.image_subscriber = self.create_subscription(Image, '/camera_sensor/image_raw', self.image_callback, 1)

    def image_callback(self, msg):
        self.lasted_image = msg

    def record_image(self):
        if self.lasted_image is not None:
            pose = self.get_current_pose()
            cv_iamge = self.cv_bridge.imgmsg_to_cv2(self.lasted_image)
            cv2.imwrite(f'{self.image_save_path}img_{pose.translation.x:3.2f}_{pose.translation.y:3.2f}_.png',
                 cv_iamge
                 )

    def get_point_by_xyyaw(self, x, y, yaw):
        """
        return Pose object from x, y, yaw
        """
        pose = PoseStamped()
        pose.header.frame_id = "map"
        pose.pose.position.x = x
        pose.pose.position.y = y
        q = quaternion_from_euler(0,0,yaw)
        pose.pose.orientation.x = q[0]
        pose.pose.orientation.y = q[1]
        pose.pose.orientation.z = q[2]
        pose.pose.orientation.w = q[3]

        return pose

    def init_robot_pose(self):
        """
        初始化机器人位置
        """
        self.init_pose = self.get_parameter('init_point').value
        init_pose = self.get_point_by_xyyaw(self.init_pose[0], self.init_pose[1], self.init_pose[2])
        self.setInitialPose(init_pose)
        self.waitUntilNav2Active()

    def get_target_points(self):
        """
        获取巡逻目标点列表
        """
        points = []
        self.target_points_ = self.get_parameter('target_points').value
        for indx in range(int(len(self.target_points_)/3)):
            x = self.target_points_[indx*3]
            y = self.target_points_[indx*3+1]
            yaw = self.target_points_[indx*3+2]
            # point = self.get_point_by_xyyaw(x, y, yaw)
            points.append([x,y,yaw])
            self.get_logger().info(f'target_point: {x}, {y}, {yaw}')
        return points
    
    def nav_to_pose(self,target_point):
        """
        导航到指定位置
        """
        self.goToPose(target_point)
        while not self.isTaskComplete():
            feedback = self.getFeedback()
            self.get_logger().info(f'剩余距离{feedback.distance_remaining}')

            result = self.getResult()
            self.get_logger().info(f'导航结果: {result}')
    def get_current_pose(self):
        """
        获取机器人当前位置
        """
        while rclpy.ok():
            try:
                tf = self.buffer.lookup_transform(
                    'map', 'base_footprint', rclpy.time.Time(seconds=0), rclpy.time.Duration(seconds=1))
                transform = tf.transform
                # rotation_euler = euler_from_quaternion([
                #     transform.rotation.x,
                #     transform.rotation.y,
                #     transform.rotation.z,
                #     transform.rotation.w
                # ])
                self.get_logger().info(
                    f'平移:{transform.translation}')
                return transform
            except Exception as e:
                self.get_logger().warn(f'不能够获取坐标变换，原因: {str(e)}')

    def speech_text(self, text):
        """
        语音播报
        """
        while not self.speech_client.wait_for_service(timeout_sec=1.0):
            self.get_logger().info('语音服务未上线，等待中...')
        request = SpeechText.Request()
        request.text = text
        future = self.speech_client.call_async(request)
        rclpy.spin_until_future_complete(self, future)
        if future.result() is not None:
            response = future.result()
            if response.result == True:
                self.get_logger().info('语音合成中')
            else:
                self.get_logger().warn('语音合成失败')
        else:
            self.get_logger().warn('语音合成响应失败 %r' % (future.exception(),))
def main():
    rclpy.init()
    partol = PartolNode()
    partol.speech_text('正在初始化位置')
    # rclpy.spin(partol)
    partol.init_robot_pose()
    partol.speech_text('初始化位置完成')

    while rclpy.ok():
        points = partol.get_target_points()
        for point in points:
            x,y,yaw = point[0],point[1],point[2]
            target_pose = partol.get_point_by_xyyaw(x,y,yaw)
            partol.speech_text(f'正在前往{x},{y}')
            partol.nav_to_pose(target_pose)
            partol.speech_text(f'到达目标点{x},{y},正在准备记录图像')
            partol.record_image()
            partol.speech_text(f'图像记录完成')

    rclpy.shutdown()