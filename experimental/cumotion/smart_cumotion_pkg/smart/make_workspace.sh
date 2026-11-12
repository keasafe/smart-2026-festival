#!/bin/bash

set -e

SRC_DIR="/home/smart/ros2_ws/src/smart/smart"
DEST_DIR="/home/smart/ros2_ws/src/smart/meshes/visual"

# 터미널에서 인자값($1)을 입력받았는지 확인하고, 없으면 기본값(25000) 설정
TARGET_POINTS=${1:-25000}

echo "=================================================="
echo " 🚀 로봇 양팔 작업 영역(Workspace) 자동 갱신 스크립트"
echo " 🎯 설정된 목표 샘플링 포인트: $TARGET_POINTS 개"
echo "=================================================="

cd $SRC_DIR

echo -e "\n▶ [1/4] 점 데이터 생성 (find_workspace.py 실행 중...)"
# 파이썬 스크립트 뒤에 TARGET_POINTS 변수를 넘겨줍니다.
python3 find_workspace.py $TARGET_POINTS

echo -e "\n▶ [2/4] STL 파일 굽기 (bake_stl.py 실행 중...)"
python3 bake_stl.py

echo -e "\n▶ [3/4] 기존(옛날) STL 파일 삭제 중..."
rm -f $DEST_DIR/workspace_left_safe.stl
rm -f $DEST_DIR/workspace_right_safe.stl
echo "  -> 🗑️ 삭제 완료"

echo -e "\n▶ [4/4] 새로 구워진 STL 파일을 visual 폴더로 이동 중..."
mv $SRC_DIR/workspace_left_safe.stl $DEST_DIR/
mv $SRC_DIR/workspace_right_safe.stl $DEST_DIR/
echo "  -> 🚚 이동 완료"

echo "=================================================="
echo " 🎉 자동화 작업이 모두 성공적으로 끝났습니다!"
echo " 이제 RViz를 켜서 갱신된 방어막 돔을 확인하세요."
echo "=================================================="