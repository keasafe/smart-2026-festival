import rclpy
from rclpy.node import Node
from visualization_msgs.msg import Marker

class DualMeshPublisher(Node):
    def __init__(self):
        super().__init__('dual_workspace_mesh_publisher')
        self.publisher_ = self.create_publisher(Marker, 'workspace_marker', 10)
        self.timer = self.create_timer(1.0, self.timer_callback)
        self.get_logger().info("RViz에 양팔(Left, Right) STL 작업 영역을 발행합니다.")

    def create_marker(self, side, marker_id, color):
        marker = Marker()
        marker.header.frame_id = "base_link"
        marker.header.stamp = self.get_clock().now().to_msg()
        marker.ns = "workspace"
        marker.id = marker_id
        
        marker.type = Marker.MESH_RESOURCE
        marker.action = Marker.ADD
        
        # 왼팔/오른팔 각각의 파일 경로 지정
        marker.mesh_resource = f"package://smart/meshes/visual/workspace_{side}_safe.stl"
        
        marker.scale.x = 1.0
        marker.scale.y = 1.0
        marker.scale.z = 1.0
        
        # 인자로 받은 색상 적용
        marker.color.r = color[0]
        marker.color.g = color[1]
        marker.color.b = color[2]
        marker.color.a = 0.35 # 반투명 유지
        
        return marker

    def timer_callback(self):
        # 1. 왼팔 마커 퍼블리시 (파란색)
        left_color = [0.0, 0.6, 1.0]
        left_marker = self.create_marker('left', 0, left_color)
        self.publisher_.publish(left_marker)
        
        # 2. 오른팔 마커 퍼블리시 (주황색/코랄색 계열)
        right_color = [1.0, 0.4, 0.0]
        right_marker = self.create_marker('right', 1, right_color)
        self.publisher_.publish(right_marker)

def main():
    rclpy.init()
    node = DualMeshPublisher()
    rclpy.spin(node)
    rclpy.shutdown()

if __name__ == '__main__':
    main()