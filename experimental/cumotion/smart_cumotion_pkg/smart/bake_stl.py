import numpy as np
from scipy.spatial import Delaunay
import trimesh
from collections import defaultdict
import time
import os

ALPHA_VALUE = 0.15 

def bake_mesh(side):
    input_file = f'valid_points_{side}.npy'
    output_filename = f'workspace_{side}_safe.stl'
    
    print(f"\n[{side.upper()} ARM] '{input_file}' 데이터를 깎아냅니다...")
    start_time = time.time()

    if not os.path.exists(input_file):
        print(f"에러: '{input_file}' 파일이 없습니다. 생략합니다.")
        return

    points_array = np.load(input_file)
    print(f"불러온 점 개수: {len(points_array)}개")

    tri = Delaunay(points_array)
    pts = points_array[tri.simplices]

    e01 = np.linalg.norm(pts[:, 0] - pts[:, 1], axis=1)
    e02 = np.linalg.norm(pts[:, 0] - pts[:, 2], axis=1)
    e03 = np.linalg.norm(pts[:, 0] - pts[:, 3], axis=1)
    e12 = np.linalg.norm(pts[:, 1] - pts[:, 2], axis=1)
    e13 = np.linalg.norm(pts[:, 1] - pts[:, 3], axis=1)
    e23 = np.linalg.norm(pts[:, 2] - pts[:, 3], axis=1)
    
    max_edges = np.maximum.reduce([e01, e02, e03, e12, e13, e23])
    valid_tets = tri.simplices[max_edges < ALPHA_VALUE]

    face_counts = defaultdict(int)
    for tet in valid_tets:
        faces = [
            tuple(sorted([tet[0], tet[1], tet[2]])),
            tuple(sorted([tet[0], tet[1], tet[3]])),
            tuple(sorted([tet[0], tet[2], tet[3]])),
            tuple(sorted([tet[1], tet[2], tet[3]]))
        ]
        for f in faces:
            face_counts[f] += 1
            
    boundary_faces = [f for f, count in face_counts.items() if count == 1]
    
    mesh = trimesh.Trimesh(vertices=points_array, faces=boundary_faces)
    mesh.fix_normals() 
    mesh.export(output_filename)
    
    end_time = time.time()
    print(f"[{side.upper()}] 완료! '{output_filename}' 생성 (소요 시간: {end_time - start_time:.2f}초)")

def main():
    print(f"양팔 작업 영역에 대해 Alpha={ALPHA_VALUE} 설정으로 STL 추출을 시작합니다.")
    bake_mesh('left')
    bake_mesh('right')

if __name__ == '__main__':
    main()