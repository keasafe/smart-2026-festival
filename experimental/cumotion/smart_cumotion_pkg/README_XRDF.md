# SMART cuMotion configuration

Status: loads in bundled cuMotion 1.1.0a2, but collision geometry still needs manual tuning.

Use `config/smart_cumotion.xrdf` (XRDF 2.0) with `urdf/smart_cumotion.urdf`.
The original `urdf/smart.urdf` is preserved. The planning copy changes ONLY the
left/right continuous wheel joints to fixed joints; XML formatting also changes.
The original model fails with `Bad optional access` in the bundled library.

Active joints: spine plus seven joints on each arm (15 total).
Tool frames: L_end_link and R_end_link. Head and grippers stay at their defaults.
The base stays stationary throughout planning.
Default pose: spine 0.2 m, L_arm_joint 1 rad, R_arm_joint -1 rad; other joints zero.
Acceleration and jerk values are provisional and must be replaced with verified limits.

## Loading in Isaac Sim

Enable `isaacsim.robot_motion.cumotion`, then use its Python environment:

```python
from isaacsim.robot_motion.cumotion import load_cumotion_robot
robot = load_cumotion_robot(
    directory="C:/isaacsim/smart",
    urdf_filename="urdf/smart_cumotion.urdf",
    xrdf_filename="config/smart_cumotion.xrdf",
)
```

## Validation and remaining work

`config/cumotion_validation.json` records actual library loading and an independent
pairwise sphere-distance check using cuMotion forward kinematics and XRDF exclusions.
The current conservative geometry covers the entire mesh bounding boxes (1,100 spheres).
Ten non-excluded link pairs still overlap at the selected default pose. These include
shoulder/elbow, arm/wrist, and end-frame/gripper pairs, symmetrically on both sides.
Do not treat this as a collision-free or execution-ready planner configuration.

In Robot Description Editor (`isaacsim.robot_setup.xrdf_editor`), inspect and reduce
excess sphere coverage around those links. Check the mesh shape before adding exclusions.
Retain arm-to-arm and arm-to-body collision checks. Validate the gripper geometry at the
actual commanded opening. Re-run validation after exporting. No trajectories were executed.

The native automatic sphere generator was tried but did not adequately cover these CAD
meshes; its incomplete geometry is not used in the delivered files.

From C:/isaacsim in PowerShell:

```powershell
& .\kit\python\python.exe smart\validate_cumotion.py
```

Exit code 2 means sphere overlaps remain. Loading errors also produce a nonzero exit.
To regenerate the conservative drafts (this overwrites manual XRDF edits):

```powershell
& .\kit\python\python.exe smart\generate_xrdf.py
```

`smart.xrdf` is the original XRDF 1.0 draft; `smart_v2.xrdf` is its 2.0 equivalent
at the zero pose. Prefer `smart_cumotion.xrdf` for the selected lifted/bent pose.
