"""Generate a conservative XRDF draft from SMART's binary STL collision meshes.

Run with Isaac Sim's kit/python/python.exe; no third-party packages required.
"""

import itertools
import json
import math
import re
from pathlib import Path
import struct
import xml.etree.ElementTree as ET


ROOT = Path(__file__).resolve().parent


def generate():
    robot = ET.parse(ROOT / "urdf/smart.urdf").getroot()
    joints = robot.findall("joint")
    active = [j.attrib["name"] for j in joints if j.attrib["name"] == "spine_joint"
              or (j.attrib["name"].startswith(("L_", "R_"))
                  and j.attrib["type"] == "revolute")]
    assert len(active) == 15
    defaults = {j.attrib["name"]: 0.0 for j in joints if j.attrib["type"] != "fixed"}
    # Stationary-base planning copy; preserve the source URDF.
    for joint in joints:
        if joint.attrib['name'] in ('left_joint', 'right_joint'):
            joint.set('type', 'fixed')
            defaults.pop(joint.attrib['name'])
    ET.indent(robot)
    ET.ElementTree(robot).write(ROOT / 'urdf/smart_cumotion.urdf', encoding='utf-8', xml_declaration=True)
    for joint in joints:
        limit = joint.find("limit")
        if joint.attrib["name"] in defaults and limit is not None:
            assert float(limit.attrib["lower"]) <= 0 <= float(limit.attrib["upper"])

    spheres = {}
    for link in robot.findall("link"):
        name = link.attrib["name"]
        spheres[name] = []
        for collision in link.findall("collision"):
            mesh = collision.find("geometry/mesh")
            path = ROOT / mesh.attrib["filename"].removeprefix("package://smart/")
            raw = path.read_bytes()
            count = struct.unpack_from("<I", raw, 80)[0]
            assert len(raw) == 84 + count * 50, path
            vertices = [struct.unpack_from("<3f", raw, 84 + i * 50 + 12 + v * 12)
                        for i in range(count) for v in range(3)]
            scale = list(map(float, mesh.attrib.get("scale", "1 1 1").split()))
            origin = collision.find("origin")
            offset = list(map(float, origin.attrib.get("xyz", "0 0 0").split()))
            assert all(float(x) == 0 for x in origin.attrib.get("rpy", "0 0 0").split())
            vertices = [[v[k] * scale[k] + offset[k] for k in range(3)] for v in vertices]
            low = [min(v[k] for v in vertices) for k in range(3)]
            high = [max(v[k] for v in vertices) for k in range(3)]
            # Cover the entire mesh AABB with spheres enclosing 6 cm cells.
            # This covers the mesh interior too, but can overestimate concave shapes.
            divisions = [max(1, math.ceil((high[k] - low[k]) / 0.06)) for k in range(3)]
            widths = [(high[k] - low[k]) / divisions[k] for k in range(3)]
            radius = math.sqrt(sum(w * w for w in widths)) / 2 + 0.00001
            for cell in itertools.product(*(range(n) for n in divisions)):
                center = [round(low[k] + (cell[k] + 0.5) * widths[k], 7) for k in range(3)]
                spheres[name].append({"center": center, "radius": round(radius, 7)})
            assert all(any(sum((v[k] - s["center"][k]) ** 2 for k in range(3))
                               <= s["radius"] ** 2 for s in spheres[name]) for v in vertices)

    ignore = {}
    for joint in joints:
        ignore.setdefault(joint.find("parent").attrib["link"], []).append(joint.find("child").attrib["link"])
    data = {
        "format": "xrdf", "format_version": 1.0,
        "modifiers": [{"set_base_frame": "base_link"}],
        "default_joint_positions": defaults,
        "cspace": {"joint_names": active,
                   "acceleration_limits": [0.5 if n == "spine_joint" else 2.0 for n in active],
                   "jerk_limits": [5.0 if n == "spine_joint" else 20.0 for n in active]},
        "tool_frames": ["L_end_link", "R_end_link"],
        "collision": {"geometry": "smart_collision", "buffer_distance": {n: 0.0 for n in spheres}},
        "self_collision": {"geometry": "smart_collision", "ignore": ignore},
        "geometry": {"smart_collision": {"spheres": spheres}},
    }
    # Emit YAML-compatible scientific notation (1.0e-07, not 1e-07).
    def scalar(item):
        return re.sub(r'(?<![.\d])(\d+)(e[+-]\d+)', r'\1.0\2', json.dumps(item))

    # Emit readable YAML using JSON scalars (also valid YAML).
    def yaml_lines(value, indent=0):
        lines = []
        for key, item in value.items():
            prefix = " " * indent + key + ":"
            if isinstance(item, dict):
                lines.append(prefix)
                lines.extend(yaml_lines(item, indent + 2))
            elif isinstance(item, list) and item and isinstance(item[0], dict):
                lines.append(prefix)
                lines.extend(" " * (indent + 2) + "- " + scalar(v) for v in item)
            else:
                lines.append(prefix + " " + scalar(item))
        return lines

    header = ("# DRAFT: conservative AABB collision spheres; inspect in XRDF Editor.\n"
              "# Acceleration/jerk limits are placeholders, NOT manufacturer ratings.\n"
              "# Default pose and self-collision exclusions require validation.\n"
              "# Head, wheels and grippers are held at default positions during planning.\n")
    output = ROOT / "config/smart.xrdf"
    output.write_text(header + "\n".join(yaml_lines(data)) + "\n", encoding="utf-8")
    data['format_version'] = 2.0
    data['world_collision'] = data.pop('collision')
    (ROOT / 'config/smart_v2.xrdf').write_text(header + '\n'.join(yaml_lines(data)) + '\n', encoding='utf-8')
    data['default_joint_positions'].update(spine_joint=0.2, L_arm_joint=1.0, R_arm_joint=-1.0)
    (ROOT / 'config/smart_cumotion.xrdf').write_text(header + '\n'.join(yaml_lines(data)) + '\n', encoding='utf-8')
    print(f"Created {output}: {len(active)} active joints, {len(spheres)} links, "
          f"{sum(map(len, spheres.values()))} spheres. All mesh vertices covered.")


if __name__ == "__main__":
    generate()
