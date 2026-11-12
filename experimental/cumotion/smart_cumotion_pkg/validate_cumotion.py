"""Load SMART with the bundled cuMotion library without starting the simulator."""

import importlib.util
import json
import os
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parent
ISAAC = ROOT.parent
paths = [ISAAC / "exts/isaacsim.robot_motion.cumotion/pip_prebundle"]
paths += list((ISAAC / "extscache").glob("omni.kit.pip_archive-*/pip_prebundle"))
paths += list((ISAAC / "extscache").glob("omni.cip.pip-*/pip_prebundle"))
DLL_HANDLES = []
for path in paths:
    sys.path.insert(0, str(path))
    DLL_HANDLES.append(os.add_dll_directory(str(path)))

import cumotion
import numpy as np
import yaml


def load_description(xrdf_path):
    normalizer = ISAAC / "exts/isaacsim.robot_motion.cumotion/isaacsim/robot_motion/cumotion/impl/urdf_normalize.py"
    spec = importlib.util.spec_from_file_location("urdf_normalize", normalizer)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    urdf = module.normalize_urdf_for_urdfdom((ROOT / "urdf/smart_cumotion.urdf").read_text())
    return cumotion.load_robot_from_memory(xrdf_path.read_text(), urdf)


def main():
    xrdf_path = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "config/smart_cumotion.xrdf"
    description = load_description(xrdf_path)
    q = description.default_cspace_configuration()
    assert description.num_cspace_coords() == 15
    assert description.kinematics().within_cspace_limits(q, True)
    assert set(description.tool_frame_names()) == {'L_end_link', 'R_end_link'}
    data = yaml.safe_load(xrdf_path.read_text())
    geometry = data['geometry'][data['self_collision']['geometry']]['spheres']
    ignored = {frozenset((a, b)) for a, values in data['self_collision'].get('ignore', {}).items() for b in values}
    transformed = {}
    for frame, spheres in geometry.items():
        pose = description.kinematics().pose(q, frame)
        centers = np.array([s['center'] for s in spheres], dtype=float) @ pose.rotation.matrix().T + np.asarray(pose.translation).reshape(3)
        transformed[frame] = centers, np.array([s['radius'] for s in spheres], dtype=float)
    pairs = []
    frames = list(transformed)
    for i, a in enumerate(frames):
        ca, ra = transformed[a]
        for b in frames[i + 1:]:
            if frozenset((a, b)) in ignored:
                continue
            cb, rb = transformed[b]
            if np.any(np.linalg.norm(ca[:, None, :] - cb[None, :, :], axis=2) < ra[:, None] + rb[None, :]):
                pairs.append([a, b])
    report = {
        "cumotion_version": cumotion.__version__,
        "xrdf": str(xrdf_path),
        "load_passed": True,
        "collision_check_method": "cuMotion FK and pairwise sphere distances with XRDF ignore pairs",
        "active_joints": [description.cspace_coord_name(i) for i in range(description.num_cspace_coords())],
        "world_spheres": sum(len(s) for s in geometry.values()),
        "self_collision_pairs_at_default": pairs,
        "default_pose_collision_free": not bool(pairs),
        "trajectory_execution_tested": False,
        "geometry_method": "conservative mesh AABB coverage",
        "ready_for_planning": False,
    }
    (ROOT / "config/cumotion_validation.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))
    return 0 if not pairs else 2


if __name__ == "__main__":
    sys.exit(main())
