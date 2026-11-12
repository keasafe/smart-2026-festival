import numpy as np
from scipy.spatial import Delaunay
import trimesh
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, Button
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import warnings

warnings.filterwarnings('ignore')

def main():
    print("점 데이터를 불러오고 삼각망을 구성 중입니다. 잠시만 대기해 주세요...")
    
    # 1. 점 데이터 로드
    try:
        points = np.load('valid_points_right.npy')
    except FileNotFoundError:
        print("에러: 'valid_points.npy' 파일이 없습니다. 1_generate_points.py를 먼저 실행하세요.")
        return

    # 2. 3D 삼각망(Delaunay) 사전 고속 연산 (1회만 수행)
    tri = Delaunay(points)
    pts = points[tri.simplices]
    
    e01 = np.linalg.norm(pts[:, 0] - pts[:, 1], axis=1)
    e02 = np.linalg.norm(pts[:, 0] - pts[:, 2], axis=1)
    e03 = np.linalg.norm(pts[:, 0] - pts[:, 3], axis=1)
    e12 = np.linalg.norm(pts[:, 1] - pts[:, 2], axis=1)
    e13 = np.linalg.norm(pts[:, 1] - pts[:, 3], axis=1)
    e23 = np.linalg.norm(pts[:, 2] - pts[:, 3], axis=1)
    
    max_edges = np.maximum.reduce([e01, e02, e03, e12, e13, e23])

    # 3. GUI 시각화 창 설정
    fig = plt.figure(figsize=(10, 8))
    ax = fig.add_subplot(111, projection='3d')
    plt.subplots_adjust(bottom=0.25) # UI를 위해 아래쪽 공간 확보
    
    ax.set_title("Interactive Workspace Sculptor")
    ax.set_xlabel('X')
    ax.set_ylabel('Y')
    ax.set_zlabel('Z')
    
    # 축 스케일 고정 (찌그러짐 방지 및 속도 향상)
    ax.set_xlim([points[:, 0].min(), points[:, 0].max()])
    ax.set_ylim([points[:, 1].min(), points[:, 1].max()])
    ax.set_zlim([points[:, 2].min(), points[:, 2].max()])
    try:
        ax.set_box_aspect((np.ptp(points[:,0]), np.ptp(points[:,1]), np.ptp(points[:,2])))
    except AttributeError:
        pass

    global current_boundary_faces
    current_boundary_faces = []

    # 화면 업데이트 함수 (슬라이더 조작 시 호출)
    def update(val):
        global current_boundary_faces
        alpha = slider.val
        
        # 알파 값 이하의 사면체(조각)만 남기기
        valid_tets = tri.simplices[max_edges < alpha]
        
        ax.collections.clear() # 이전 3D 메쉬 지우기
        
        if len(valid_tets) == 0:
            fig.canvas.draw_idle()
            return
            
        # NumPy 고속 벡터화 연산으로 겉표면만 순식간에 추출
        f1 = valid_tets[:, [0, 1, 2]]
        f2 = valid_tets[:, [0, 1, 3]]
        f3 = valid_tets[:, [0, 2, 3]]
        f4 = valid_tets[:, [1, 2, 3]]
        
        all_faces = np.vstack([f1, f2, f3, f4])
        all_faces.sort(axis=1)
        
        unique_faces, counts = np.unique(all_faces, axis=0, return_counts=True)
        current_boundary_faces = unique_faces[counts == 1]
        
        if len(current_boundary_faces) > 0:
            vertices = points[current_boundary_faces]
            # 실시간 렌더링 속도를 위해 테두리(edgecolor)는 껐습니다.
            poly = Poly3DCollection(vertices, alpha=0.4, facecolor='royalblue', edgecolor='none')
            ax.add_collection3d(poly)
            
        fig.canvas.draw_idle()

    # 4. 슬라이더(Slider) UI 생성
    ax_slider = plt.axes([0.15, 0.1, 0.65, 0.03])
    # 알파값 범위 설정: 0.05(초고해상도) ~ 0.40(볼록 껍질 수준)
    slider = Slider(ax_slider, 'Alpha (m)', valmin=0.05, valmax=0.40, valinit=0.15, valstep=0.01)
    slider.on_changed(update)

    # 5. 저장 버튼(Button) UI 생성
    ax_button = plt.axes([0.4, 0.03, 0.2, 0.05])
    button = Button(ax_button, 'Save to STL', color='lightgreen', hovercolor='palegreen')

    def save_to_stl(event):
        global current_boundary_faces
        if len(current_boundary_faces) == 0:
            print("저장할 표면 데이터가 없습니다. 알파 값을 올려주세요.")
            return
            
        mesh = trimesh.Trimesh(vertices=points, faces=current_boundary_faces)
        mesh.fix_normals()
        filename = 'workspace_left_safe.stl'
        mesh.export(filename)
        
        print(f"\n==============================================")
        print(f"🎉 성공! 현재 형태(Alpha={slider.val:.2f})가 저장되었습니다.")
        print(f"   파일 위치: {filename}")
        print(f"==============================================\n")
        button.label.set_text('SAVED!') # 버튼 글씨 변경
        fig.canvas.draw_idle()

    button.on_clicked(save_to_stl)

    # 초기 화면 렌더링
    print("완료! 시각화 창이 열립니다. 슬라이더를 움직여보세요.")
    update(0.15)
    plt.show()

if __name__ == '__main__':
    main()