import rclpy
from rclpy.node import Node
from moveit_msgs.srv import GetStateValidity
import numpy as np
import ikpy.chain
import warnings
import sys  # <--- [수정 1] 외부 인자값을 받기 위해 sys 라이브러리 추가!
warnings.filterwarnings('ignore')

class DualPointGenerator(Node):
    def __init__(self):
        super().__init__('dual_point_generator')
        self.cli = self.create_client(GetStateValidity, '/check_state_validity')
        
        while not self.cli.wait_for_service(timeout_sec=1.0):
            self.get_logger().info('MoveIt 충돌 검사 서비스 대기 중...')

        self.urdf_file = "/home/dohyeon/ros2_ws/src/smart/urdf/smart.urdf"
        self.active_mask = [False, True, True, True, True, True, True, True, True, False]
        
        # 양팔 설정을 딕셔너리로 통합
        self.arm_configs = {
            'left': {
                'group': 'left_arm',
                'joints': ['spine_joint', 'L_shoulder_joint1', 'L_shoulder_joint2', 'L_elbow_joint', 'L_arm_joint', 'L_wrist_joint1', 'L_wrist_joint2', 'L_wrist_joint3'],
                'path': ["base_link", "spine_joint", "spine_link", "L_shoulder_joint1", "L_shoulder_link1", "L_shoulder_joint2", "L_shoulder_link2", "L_elbow_joint", "L_elbow_link", "L_arm_joint", "L_arm_link", "L_wrist_joint1", "L_wrist_link1", "L_wrist_joint2", "L_wrist_link2", "L_wrist_joint3", "L_wrist_link3", "L_end_joint", "L_end_link"],
                'output': 'valid_points_left.npy'
            },
            'right': {
                'group': 'right_arm',
                'joints': ['spine_joint', 'R_shoulder_joint1', 'R_shoulder_joint2', 'R_elbow_joint', 'R_arm_joint', 'R_wrist_joint1', 'R_wrist_joint2', 'R_wrist_joint3'],
                'path': ["base_link", "spine_joint", "spine_link", "R_shoulder_joint1", "R_shoulder_link1", "R_shoulder_joint2", "R_shoulder_link2", "R_elbow_joint", "R_elbow_link", "R_arm_joint", "R_arm_link", "R_wrist_joint1", "R_wrist_link1", "R_wrist_joint2", "R_wrist_link2", "R_wrist_joint3", "R_wrist_link3", "R_end_joint", "R_end_link"],
                'output': 'valid_points_right.npy'
            }
        }

    def generate(self):
        voxel_size = 0.01
        max_attempts = 1000000
        target_points = 50000 # 기본값
        
        if len(sys.argv) > 1:
            try:
                target_points = int(sys.argv[1])
            except ValueError:
                self.get_logger().warn("입력한 인자값이 숫자가 아닙니다. 기본값(25000)을 사용합니다.")
        # ==========================================
        
        for side, config in self.arm_configs.items():
            self.get_logger().info(f"\n====================================\n[{side.upper()} ARM] 초고속 사전 필터링 시작\n====================================")
            chain = ikpy.chain.Chain.from_urdf_file(self.urdf_file, base_elements=config['path'], active_links_mask=self.active_mask)
            
            valid_points = []
            occupied_voxels = set()
            
            for i in range(max_attempts):
                if len(valid_points) >= target_points:
                    self.get_logger().info(f"[{side.upper()}] 목표 공간 밀도 달성! 조기 종료합니다.")
                    break

                ikpy_joints = [0.0] * len(chain.links)
                ros_joints = []
                
                for j, link in enumerate(chain.links):
                    if self.active_mask[j]:
                        lower, upper = link.bounds
                        if lower is None or np.isinf(lower): lower = -np.pi
                        if upper is None or np.isinf(upper): upper = np.pi
                        if lower > upper: lower, upper = upper, lower
                        val = np.random.uniform(lower, upper)
                        ikpy_joints[j] = val
                        ros_joints.append(val)
                
                fk = chain.forward_kinematics(ikpy_joints)
                x, y, z = fk[0, 3], fk[1, 3], fk[2, 3]
                voxel_idx = (int(x / voxel_size), int(y / voxel_size), int(z / voxel_size))
                
                if voxel_idx in occupied_voxels:
                    continue
                    
                req = GetStateValidity.Request()
                req.robot_state.joint_state.name = config['joints']
                req.robot_state.joint_state.position = ros_joints
                req.group_name = config['group']
                
                future = self.cli.call_async(req)
                rclpy.spin_until_future_complete(self, future)
                res = future.result()
                
                if res.valid:
                    valid_points.append([x, y, z])
                    occupied_voxels.add(voxel_idx)
                    
                if i % 500 == 0:
                    self.get_logger().info(f"[{side.upper()}] 시도 횟수: {i}/{max_attempts} | 고유 영역: {len(valid_points)}개")

            np.save(config['output'], np.array(valid_points))
            self.get_logger().info(f"[{side.upper()}] 추출 완료! '{config['output']}'에 저장되었습니다.\n")

def main():
    rclpy.init()
    node = DualPointGenerator()
    node.generate()
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()