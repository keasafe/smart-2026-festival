# SOURCES

이 저장소의 각 경로가 어디서 왔는지 기록한다. 날짜는 파일 수정 시각(KST)이다.

- 로컬 = domon의 PC `/home/dohyeon/ros2_ws/src/` (원본은 읽기만 했다)
- Drive(개인) = domon 개인 Google Drive
- Drive(팀) = 팀 공유 폴더 `2026_PROJECT/`

| 저장소 경로 | 출처 | 소유 | 수정일 | 비고 |
|---|---|---|---|---|
| `src/smart/` | 로컬 `smart/` | domon | 2026-10-29 | 현재 URDF 패키지. 로컬 `smart.zip`, Drive(팀) `공학페스티벌/old/smart.zip`과 내용이 같다. **`R_shoulder_joint1` 관절 범위 1건만 수정했다** (README 참고). |
| `src/smart_robo_moveit_config/` | 로컬 `smart_robo_moveit_config/` | domon | 2026-10-29 | 최종 MoveIt 설정. 로컬 zip, Drive(팀) `공학페스티벌/smart_robo_moveit_config.zip`과 같다. |
| `scripts/ik_solver_lib.py` | 로컬 `ik_solver_lib.py` | domon | 2026-10-21 | 가장 최신 IK 라이브러리. Drive(팀) `공학페스티벌/old/ik_solver_lib.py`(10-17, 팀원 사본)는 넣지 않았다. |
| `history/2026-10-07_fes/smart_fes_moveit_config/` | 로컬 `smart_fes_moveit_config/` | domon | 2026-10-07 | `config/motion_library/` 포함. 로컬 zip, Drive(팀) `공학페스티벌/old/smart_fes_moveit_config.zip`과 같다. |
| `history/2026-10-07_fes/smart/` | Drive(개인) `smart.zip` | domon | 2026-10-07 | SolidWorks→URDF export(catkin 형식). `export.log`는 제외했다. |
| `history/2026-10-21_festival/smart_festival_moveit_config/` | 로컬 `smart_festival_moveit_config/` | domon | 2026-10-21 | `config/initial_positions.yaml`은 2026-11-12 09:46에 로컬에서 수정됐다(spine 0 → 0.100). 현재 내용을 넣었다. 로컬 zip과 Drive(팀) `공학페스티벌/old/smart_festival_moveit_config.zip`은 이 한 줄(spine 0)만 다르다. |
| `history/2026-10-21_smart_urdf_nav/smart.urdf` | Drive(개인) `smart.urdf` | domon | 2026-10-21 | Oct-7 형상에 `nav_base_link`, `imu_link`, `laser_frame`, `camera_link`, `L_tcp`/`R_tcp`, test 링크를 추가했다. 메시는 들어 있지 않다. |
| `history/2026-10-22_smarttt/smarttt/` | Drive(개인) `공페/smarttt.zip` | domon | 2026-10-22 | SolidWorks export. 패키지명은 `smarttt`이다. `export.log`는 제외했다. |
| `history/2026-10-27_smart_teammate-uploaded/smart/` | Drive(팀) `공학페스티벌/1028/smart/` | teammate-uploaded copy | URDF 10-27, 나머지 10-21~10-22 | domon의 패키지를 팀원이 올린 사본이다. 소품 STL 10개, `.DS_Store`, `._*`는 제외했다. |
| `history/2026-10-28_smart_export/smart/` | Drive(개인) `공페/smart.zip` | domon | 2026-10-28 | SolidWorks export. 10-29 `src/smart`의 바탕이다. `export.log`는 제외했다. |
| `experimental/cumotion/motion_backend.py` | 로컬 `motion_backend.py` | domon | 2026-09-27 | `SMART_USE_CUMOTION=1`이면 cuMotion 파이프라인을 쓰게 한다. |
| `experimental/cumotion/smart_cumotion_pkg/` | Drive(개인) `smart_cumotion/` | domon | 2026-09-26~27 | 2026-09-26 무렵의 smart 패키지와 XRDF, Isaac Sim 파일. `*.npy`(11.5 MB), `frames_*.pdf`, `__pycache__/`, Isaac Sim USD 변환본(`meshes/visual/smart/`)은 제외했다. |
| `experimental/cumotion/smart_cumotion_plugin_recovered/` | 로컬 `.cumotion_runtime/install/smart_cumotion/share/smart_cumotion/` | domon | 2026-09-27 | install 공간에만 남아 있던 `package.xml`, `plugins.xml`, `config/cumotion_planning.yaml`, `launch/move_group.launch.py`. C++ 소스는 없고 `.so`는 넣지 않았다. |

## 비교했지만 넣지 않은 것

| 대상 | 이유 |
|---|---|
| 로컬 `smart.zip`, `smart_*_moveit_config.zip` | 압축을 푼 내용이 로컬 폴더와 같다. 다른 점은 festival `initial_positions.yaml` 한 줄뿐이다. |
| Drive(팀) `공학페스티벌/old/*.zip`, `공학페스티벌/smart_robo_moveit_config.zip` | 로컬과 같다(festival은 위와 같은 한 줄만 다르다). |
| Drive(개인) `공페/meshes/` (10-22) | 짝이 되는 URDF가 없는 메시 묶음이다. smarttt나 10-28 export의 메시와도 다르다. |
| SolidWorks `export.log` (1.3~5.7 MB) | 변환 도구의 로그다. Windows 사용자 경로(실명)가 들어 있다. |
| 팀원 사본의 소품 STL (`desk`, `*_box`, `*_basket`, `pen*_holder`) | URDF가 참조하지 않는다. 팀원이 만든 것으로 보인다. |
| `.cumotion_runtime/`의 NVIDIA SDK, tarball, venv, build, log, `original_clients/` | 외부 SDK와 빌드 산출물이다. `original_clients/`는 비교용 사본이다. |
| `libsmart_cumotion_planner.so` | 컴파일 결과물이고 소스가 없다. |
| `smart_cumotion/smart/valid_points*.npy` | 작업영역 샘플 데이터다. `find_workspace.py`로 다시 만들 수 있다. |
| `smart_cumotion/meshes/visual/smart/` (USD) | Isaac Sim이 자동 변환한 것이다. Windows 사용자 경로(실명)가 들어 있다. |
