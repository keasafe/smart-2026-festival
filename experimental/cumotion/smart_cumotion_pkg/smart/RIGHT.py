import rclpy
from rclpy.node import Node
from moveit_msgs.srv import GetStateValidity
import numpy as np
import ikpy.chain
import warnings

warnings.filterwarnings('ignore')

class RightPointGenerator(Node):
    def __init__(self):
        super().__init__('right_point_generator')
        self.cli = self.create_client(GetStateValidity, '/check_state_validity')
        
        while not self.cli.wait_for_service(timeout_sec=1.0):
            self.get_logger().info('MoveIt 충돌 검사 서비스 대기 중...')

        # 1. [수정됨] 모든 관절 이름을 L_ 에서 R_ 로 변경
        self.joint_names = [
            'spine_joint', 'R_shoulder_joint1', 'R_shoulder_joint2', 
            'R_elbow_joint', 'R_arm_joint', 'R_wrist_joint1', 
            'R_wrist_joint2', 'R_wrist_joint3'
        ]
        
        # 2. [수정됨] URDF 링크 경로도 L_ 에서 R_ 로 변경
        urdf_file = "/home/smart/ros2_ws/src/smart/urdf/smart.urdf"
        right_arm_path = [
            "base_link", "spine_joint", "spine_link",
            "R_shoulder_joint1", "R_shoulder_link1", "R_shoulder_joint2", "R_shoulder_link2",
            "R_elbow_joint", "R_elbow_link", "R_arm_joint", "R_arm_link",
            "R_wrist_joint1", "R_wrist_link1", "R_wrist_joint2", "R_wrist_link2",
            "R_wrist_joint3", "R_wrist_link3", "R_end_joint", "R_end_link"
        ]
        self.active_mask = [False, True, True, True, True, True, True, True, True, False]
        self.chain = ikpy.chain.Chain.from_urdf_file(urdf_file, base_elements=right_arm_path, active_links_mask=self.active_mask)

    def generate(self):
        voxel_size = 0.02
        max_attempts = 1000000 
        target_points = 350000   
        
        valid_points = []
        occupied_voxels = set() 
        
        self.get_logger().info(f"[오른팔] 초고속 사전 필터링 모드 시작! (목표: {target_points}개의 고유 공간 확보)")
        
        for i in range(max_attempts):
            if len(valid_points) >= target_points:
                self.get_logger().info("목표한 공간 밀도를 모두 채웠습니다! 조기 종료합니다.")
                break

            ikpy_joints = [0.0] * len(self.chain.links)
            ros_joints = []
            
            for j, link in enumerate(self.chain.links):
                if self.active_mask[j]:
                    lower, upper = link.bounds
                    if lower is None or np.isinf(lower): lower = -np.pi
                    if upper is None or np.isinf(upper): upper = np.pi
                    if lower > upper: lower, upper = upper, lower
                    
                    val = np.random.uniform(lower, upper)
                    ikpy_joints[j] = val
                    ros_joints.append(val)
            
            fk = self.chain.forward_kinematics(ikpy_joints)
            x, y, z = fk[0, 3], fk[1, 3], fk[2, 3]
            
            voxel_idx = (int(x / voxel_size), int(y / voxel_size), int(z / voxel_size))
            
            if voxel_idx in occupied_voxels:
                continue
                
            req = GetStateValidity.Request()
            req.robot_state.joint_state.name = self.joint_names
            req.robot_state.joint_state.position = ros_joints
            
            # 3. [수정됨] MoveIt 기획 그룹 이름을 right_arm으로 변경
            req.group_name = "right_arm" 
            
            future = self.cli.call_async(req)
            rclpy.spin_until_future_complete(self, future)
            res = future.result()
            
            if res.valid:
                valid_points.append([x, y, z])
                occupied_voxels.add(voxel_idx)
                
            if i % 500 == 0:
                self.get_logger().info(f"시도 횟수: {i}/{max_attempts} | 확보된 고유 영역: {len(valid_points)}개")

        # 4. [수정됨] 왼팔 데이터와 겹치지 않게 파일 이름 변경
        points_array = np.array(valid_points)
        np.save('valid_points_right.npy', points_array)
        self.get_logger().info(f"오른팔 점 추출 완료! 'valid_points_right.npy'에 저장되었습니다.")

def main():
    rclpy.init()
    node = RightPointGenerator()
    node.generate()
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
    