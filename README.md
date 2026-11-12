# SMART: Physical AI 기반 바퀴형 범용 휴머노이드 (공학페스티벌 2026)

| 항목 | 내용 |
|---|---|
| 대회 | 공학페스티벌 – 2026 창의적 종합설계 경진대회 |
| 주최 | KIAT (한국산업기술진흥원) |
| 기간 | 2026년 9월 ~ 11월 (과제보고서 10-02 제출, 발표자료 10-28·11-04, 마지막 수정 11-10) |
| 결과 | **진행 중** (행사일과 결과는 아직 정해지지 않음) |
| 과제 | Physical AI 기반 바퀴형 범용 휴머노이드 "smart" |

바퀴형 베이스, 승강 척추, 7자유도 양팔을 가진 휴머노이드 smart의 URDF와 MoveIt 2 설정, 양팔 IK·모션 코드를 모은 저장소다.

## 로봇 구성과 내 역할

| 부위 | 구성 (URDF 기준) |
|---|---|
| 베이스 | 2륜 차동 구동 (`left_joint`, `right_joint` continuous), 2D LiDAR (`lidar_link`) |
| 척추 | `spine_joint` 직동, 0 ~ 0.25 m 승강 |
| 머리 | `head_joint` yaw ±60°, RealSense D435i (`d435i_link`, 50° 아래로 기울어짐) |
| 팔 | 7자유도 × 2 (`shoulder_joint1/2`, `elbow_joint`, `arm_joint`, `wrist_joint1/2/3`). 리치 700 mm, 18:1 감속기 |
| 그리퍼 | 2지 평행 그리퍼 × 2 (직동 관절 2개씩) |
| 연산 | Jetson Orin NX + 미니 PC |
| MoveIt | TRAC-IK (`solve_type: Distance`), OMPL / Pilz, ros2_control 400 Hz |
| 컨트롤러 | `dual_arm_controller` (척추와 양팔 14관절), `left/right_gripper_controller`, `head_group_controller` |

음성(whisper/TTS)과 표정(얼굴 GIF)은 팀원이 맡았고 이 저장소에는 없다.

**domon의 역할: 모션 플래닝, 모션 제어**
- SolidWorks에서 export한 URDF를 ROS 2 패키지로 정리하고 관절 좌표계를 손으로 고쳤다.
- MoveIt Setup Assistant로 설정 패키지를 만들었다 (계획 그룹, 컨트롤러, TRAC-IK).
- 양팔 IK 라이브러리(`ik_solver_lib.py`)를 작성했다: 양팔 동시 IK 계획과 실행, Pilz LIN/CIRC, 원호 경로, 그리퍼 제어, attention/standby/dispose 자세.
- 관절 궤적 모션 라이브러리를 만들었다 (hello, hello2, chicken, bad).
- NVIDIA cuMotion GPU 플래너를 실험했다.

## 폴더 구조

| 경로 | 내용 |
|---|---|
| `src/smart/` | **현재 URDF 패키지** (10-29, `R_shoulder_joint1` 범위 수정본). 메시, Gazebo용 `robot.sdf`, launch |
| `src/smart_robo_moveit_config/` | **최종 MoveIt 설정** (10-29). `src/smart`와 관절 이름이 맞는다 (`d435i_joint`) |
| `scripts/ik_solver_lib.py` | 양팔 IK와 모션 실행 노드 (10-21, 최신) |
| `history/` | 이전 스냅샷. `COLCON_IGNORE`가 있어 빌드에서 빠진다 |
| `history/2026-10-07_fes/` | `smart_fes_moveit_config`(TRAC-IK, 400 Hz, `config/motion_library/`)와 짝이 되는 Oct-7 SolidWorks export `smart/` |
| `history/2026-10-21_festival/` | `smart_festival_moveit_config` (새 형상, `d435i_joint`) |
| `history/2026-10-21_smart_urdf_nav/` | Oct-7 형상에 nav_base_link, imu, laser_frame, camera_link, L/R_tcp, test 링크를 더한 `smart.urdf` |
| `history/2026-10-22_smarttt/` | SolidWorks export `smarttt` (패키지명 smarttt) |
| `history/2026-10-27_smart_teammate-uploaded/` | 팀원이 올린 사본(teammate-uploaded copy). 머리 continuous, `D435i_joint`, nav 프레임 포함 |
| `history/2026-10-28_smart_export/` | SolidWorks export. 10-29 현재본의 바탕 |
| `experimental/cumotion/` | cuMotion 실험 (2026-09-26/27). `COLCON_IGNORE` 적용 |
| `docs/SOURCES.md` | 파일별 출처, 날짜, 제외한 것 |

## 버전 계보

| 날짜 | 변경 |
|---|---|
| 09-26~27 | cuMotion 실험: smart 패키지 + XRDF, `motion_backend.py` (`SMART_USE_CUMOTION=1`) → `experimental/cumotion/` |
| 10-07 | SolidWorks export (Oct-7 형상, `D435i_joint`) + `smart_fes_moveit_config` (TRAC-IK, 400 Hz, 모션 라이브러리) |
| 10-21 | `smart_festival_moveit_config` (새 형상, `d435i_joint`). Drive `smart.urdf`에 nav, TCP 프레임 추가. `ik_solver_lib.py` |
| 10-22 | `smarttt` export (새 형상) |
| 10-27 | 팀원 업로드 사본 `1028/smart` (smarttt 계열 형상, 머리 continuous, 관절 범위가 다름. 예: 양쪽 shoulder_joint1 −2.443 ~ 1.68) |
| 10-28 | `공페/smart` export (`d435i_joint`). 오른팔 체인의 영점이 잘못되어 영점에서 오른팔이 위를 향함 |
| 10-29 | 현재 `smart`: 10-28 export를 손으로 고침. 메시 경로를 `meshes/visual/`로 옮기고, `R_shoulder_joint1`, `R_wrist_joint2/3`, `R_gripper_joint2`의 rpy를 고쳐 오른팔이 왼팔의 거울상이 되게 함. `smart_robo_moveit_config` 생성 (Setup Assistant 재실행. festival과 다른 점은 SRDF 충돌 행렬뿐) |
| 11-12 | festival `initial_positions.yaml`의 spine 값을 0 → 0.100으로 로컬 수정 (fes, robo와 같은 값). 현재 내용 그대로 보관 |

## R_shoulder_joint1 관절 범위 수정 (이 저장소에서만)

| 버전 | lower | upper |
|---|---|---|
| 10-28 export (`history/2026-10-28_smart_export`) | -1.57 | 3.1416 |
| 10-29 로컬 원본 | 3.1416 | -1.57 (lower > upper, 잘못된 값) |
| **수정 후 `src/smart/urdf/smart.urdf`** | **-3.1416** | **1.57** |

수정 이유:
- **문제.** lower가 upper보다 크면 MoveIt은 이 관절의 모든 값을 범위 밖으로 본다. 그래서 `right_arm`, `dual_arm` 계획이 실패한다.
- **10-29 수정의 효과.** 10-29에 원점 rpy를 `1.3074 1.5708 0`에서 `-1.3074 1.5708 0`으로 바꿔 오른팔 영점이 왼팔의 거울상이 됐다. 영점 FK로 보면 `L_end`는 (0.2245, 0.207, 0.465), `R_end`는 (-0.2254, 0.207, 0.465)다. 10-28 export에서는 `R_end`가 z = 1.32 m로 위를 향했다.
- **대칭 규약.** 이 수정으로 회전축이 바뀌었다. 그 결과 shoulder_joint1만 **q_R = +q_L**일 때 좌우 대칭이 된다. 나머지 6개 관절은 q_R = −q_L일 때 대칭이고, 범위도 그 규약대로 부호가 반대로 맞춰져 있다. 무작위 200자세 FK로 확인했고 최대 오차는 5 mm였다.
- **올바른 범위.** 따라서 거울 대칭인 오른팔 범위는 왼팔과 같은 [-3.1416, 1.57]이다 (앞으로 180°, 뒤로 90°). 값만 맞바꾼 [-1.57, 3.1416]을 쓰면 오른팔은 앞으로는 수평까지만, 뒤로는 180°까지 가서 왼팔과 대칭이 안 된다. 10-29 편집은 축 방향이 바뀐 것을 알고 범위를 뒤집으려다 lower/upper 자리만 바꾸고 부호는 그대로 둔 것으로 본다.
- **모션 라이브러리와의 일치.** 모션 라이브러리도 같은 부호를 대칭으로 쓴다 (chicken L = R = 0.26, hello2 L = R = −0.52).
- **joint_limits.yaml.** MoveIt의 `joint_limits.yaml`(fes, festival, robo)에는 속도와 가속도만 있고 위치 한계가 없어서 고칠 것이 없었다.
- **다른 관절 검사.** 저장소의 모든 URDF와 SDF에서 lower > upper인 관절을 찾아봤고, 이 1건뿐이었다.
- 원본 `/home/dohyeon/ros2_ws`는 고치지 않았다. **실제 로봇의 모터 방향과 맞는지는 domon이 확인해야 한다.**

## 실행 방법

ROS 2 Jazzy (Ubuntu 24.04, Python 3.12)에서 사용했다.

```bash
sudo apt install ros-jazzy-moveit ros-jazzy-trac-ik-kinematics-plugin \
  ros-jazzy-ros2-control ros-jazzy-ros2-controllers ros-jazzy-joint-state-publisher-gui
git clone <this repo> smart-2026-festival && cd smart-2026-festival
colcon build --symlink-install --base-paths src   # history/, experimental/은 빌드하지 않음
source install/setup.bash

ros2 launch smart_robo_moveit_config demo.launch.py   # MoveIt + RViz + 가상 ros2_control
ros2 launch smart launch.py                           # URDF만 확인 (joint_state_publisher_gui)

# 다른 터미널에서 (move_group 실행 중일 때): attention 자세 → 양팔 IK 계획·실행
python3 scripts/ik_solver_lib.py
```

- cuMotion 경로를 쓰려면 `SMART_USE_CUMOTION=1`로 설정한다 (`experimental/cumotion/motion_backend.py`). 플러그인 C++ 소스가 없어서 지금은 재현할 수 없다.
- history의 MoveIt 설정을 써 보려면 그 시점의 URDF로 `src/smart`를 바꿔야 한다 (`$(find smart)/urdf/smart.urdf`를 include한다).

## 알려진 문제와 빠진 것

**MoveIt 설정**
- `smart_robo_moveit_config/config/smart.srdf`의 충돌 행렬은 잘못된 `R_shoulder_joint1` 범위로 생성됐다. 그래서 `R_arm_link`, `R_wrist_link1`, `R_wrist_link2`와 `d435i_link`의 충돌 검사가 `Never`로 꺼져 있다. 왼팔의 같은 쌍은 검사하고 있다. 범위를 고친 뒤 Setup Assistant의 Self-Collisions를 다시 생성하기를 권한다. SRDF는 고치지 않았다.
- `trac_ik_kinematics_plugin`이 package.xml 의존성에 없다. 따로 설치해야 한다.

**`scripts/ik_solver_lib.py`** (10-21에 작성되어 10-29 URDF 이전 기준이다. 코드는 고치지 않았다)
- `play_motion()`은 `/home/user/ros2_ws/src/deus/deus/lib/<name>.yaml` 절대경로를 쓴다. `deus`는 로봇 쪽 패키지이고 이 저장소에 없다. 모션 YAML은 `history/2026-10-07_fes/smart_fes_moveit_config/config/motion_library/`에 있다.
- `_motion_file_path()`는 `smart_s_moveit_config`라는 이름을 참조한다 (오타이고, 지금은 쓰이지 않음).
- `standby` 자세는 L_shoulder_joint1 = +50°, R = −50°다. 10-29 URDF 규약(q_R = +q_L이 대칭)에서는 이 자세가 좌우 대칭이 아니다.
- `GRIPPER_CLOSE_POSITION = -0.015`는 10-29 URDF의 왼쪽 그리퍼 범위(-0.001 ~ 0.04)를 벗어난다.
- `left_arm_controller`, `right_arm_controller`는 이 설정에 없다. 실제 이동은 `dual_arm_controller`로만 하므로 동작에는 지장이 없다.

**`src/smart` 패키지**
- `urdf/robot.sdf`(Gazebo용)는 10-28 export 형상이다. 10-29의 오른팔 수정이 반영되지 않았다.
- `launch.py`가 참조하는 `rviz/view.rviz`가 없다.
- `gz_simulator_launch.py`의 `urdf_file` 기본값 `assembly_robot.urdf`가 없다 (실제로는 robot.sdf를 읽는다).
- `world/depot.sdf`는 Gazebo Fuel에서 온라인으로 모델을 받는다.
- `package.xml`의 maintainer는 템플릿 값 그대로다.
- 현재 URDF에는 10-21 버전과 팀원 사본에 있던 `nav_base_link`, `imu_link`, `laser_frame`, `camera_link`, `L/R_tcp` 프레임이 없다. Nav2나 비전에서 필요하면 합쳐야 한다.

**history 스냅샷**
- 10-07, 10-22, 10-28 export는 catkin 형식이라 그대로는 ROS 2에서 빌드되지 않는다. 패키지 이름도 `smart`로 겹친다.
- 10-21 Drive `smart.urdf`에는 메시가 없다.
- 팀원 사본에서 URDF가 참조하지 않는 소품 STL은 뺐다.

**cuMotion 실험** (`experimental/cumotion/`)
- 플래너 플러그인(`smart_cumotion::Planner`, `::Kinematics`)의 C++ 소스는 잃어버렸고 컴파일된 `.so`만 남아 있어서 넣지 않았다. `smart_cumotion_plugin_recovered/`에는 install 공간에 남은 package.xml, plugins.xml, 파이프라인 yaml, launch만 있다.
- XRDF(`config/smart_cumotion.xrdf`)는 기본 자세에서 제외되지 않은 링크 쌍 10개의 구가 서로 겹친다 (양쪽 어깨-팔꿈치, 팔-손목, 엔드-그리퍼, 그리퍼끼리). 아직 계획에 쓸 수 없다 (`cumotion_validation.json`: `ready_for_planning: false`).
- 절대경로가 남아 있다:
  - `/home/dohyeon/...`: `smart/find_workspace.py`, `config/gazebo.launch.py` 주석
  - `/home/smart/...`: `smart/RIGHT.py`, `smart/make_workspace.sh`
  - `C:/isaacsim`: `README_XRDF.md`, `cumotion_validation.json`
- `move_group.launch.py`가 고를 수 있는 설정은 `smart_moveit_config`, `smart_prm_moveit_config`, `smart_star_moveit_config`(9월 설정)이고, 이 저장소에는 없다. `motion_backend.py`를 import하는 9월 스크립트(`pick_mov.py` 등)도 이 저장소에 없다.
- 작업영역 샘플 `valid_points*.npy`(11.5 MB)는 뺐다. `find_workspace.py`로 다시 만들 수 있다.
