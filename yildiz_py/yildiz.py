import math
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from turtlesim.msg import Pose
from std_srvs.srv import Empty


def norm(a):
    return math.atan2(math.sin(a), math.cos(a))


class Yildiz(Node):
    def __init__(self):
        super().__init__('yildiz')
        self.declare_parameter('kenar', 4.0)
        self.pub = self.create_publisher(Twist, '/turtle1/cmd_vel', 10)
        self.sub = self.create_subscription(Pose, '/turtle1/pose', self.pose_cb, 10)
        self.clear_cli = self.create_client(Empty, '/clear')
        self.pose = None

    def pose_cb(self, msg):
        self.pose = msg

    def pose_bekle(self):
        while rclpy.ok() and self.pose is None:
            rclpy.spin_once(self, timeout_sec=0.1)

    def hareket(self, lin, ang):
        t = Twist()
        t.linear.x = float(lin)
        t.angular.z = float(ang)
        self.pub.publish(t)

    def dur(self):
        self.hareket(0.0, 0.0)

    def don_hedef(self, hedef):
        while rclpy.ok():
            rclpy.spin_once(self, timeout_sec=0.05)
            hata = norm(hedef - self.pose.theta)
            if abs(hata) < 0.01:
                break
            self.hareket(0.0, max(min(4.0 * hata, 2.0), -2.0))
        self.dur()

    def go_to_goal(self, x, y, tol=0.05):
        while rclpy.ok():
            rclpy.spin_once(self, timeout_sec=0.05)
            dx = x - self.pose.x
            dy = y - self.pose.y
            mesafe = math.hypot(dx, dy)
            if mesafe < tol:
                break
            aci_hata = norm(math.atan2(dy, dx) - self.pose.theta)
            lin = min(1.5 * mesafe, 2.0) if abs(aci_hata) < 0.5 else 0.0
            self.hareket(lin, 4.0 * aci_hata)
        self.dur()

    def ileri(self, mesafe):
        rclpy.spin_once(self, timeout_sec=0.05)
        x0, y0 = self.pose.x, self.pose.y
        while rclpy.ok():
            rclpy.spin_once(self, timeout_sec=0.05)
            gidilen = math.hypot(self.pose.x - x0, self.pose.y - y0)
            if gidilen >= mesafe - 0.01:
                break
            self.hareket(min(2.0, max(0.3, 1.5 * (mesafe - gidilen))), 0.0)
        self.dur()

    def sola_don(self, derece):
        self.don_hedef(norm(self.pose.theta + math.radians(derece)))

    def temizle(self):
        if self.clear_cli.wait_for_service(timeout_sec=5.0):
            fut = self.clear_cli.call_async(Empty.Request())
            rclpy.spin_until_future_complete(self, fut)
        else:
            self.get_logger().warn('/clear servisi bulunamadı')


def main(args=None):
    rclpy.init(args=args)
    node = Yildiz()
    node.pose_bekle()

    kenar = node.get_parameter('kenar').value

    node.go_to_goal(3.0, 3.0)
    node.don_hedef(0.0)
    node.temizle()

    for _ in range(5):
        node.ileri(kenar)
        node.sola_don(144.0)

    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
