# /// script
# requires-python = ">=3.10"
# dependencies = ["trimesh>=4", "numpy", "networkx", "scipy"]
# ///
"""Check printed-part STLs: XY footprint <= 76 mm, watertight, height <= --max-height."""
import argparse
import sys

import trimesh

MAX_XY_MM = 76.0


def check(path: str, max_height: float) -> list[str]:
    m = trimesh.load_mesh(path)
    ext = m.bounding_box.extents  # x, y, z
    errs = []
    if max(ext[0], ext[1]) > MAX_XY_MM:
        errs.append(f"XY {ext[0]:.1f} x {ext[1]:.1f} mm exceeds {MAX_XY_MM} mm")
    if ext[2] > max_height:
        errs.append(f"height {ext[2]:.1f} mm exceeds {max_height} mm")
    if not m.is_watertight:
        errs.append("mesh is not watertight")
    print(f"{path}: {ext[0]:.1f} x {ext[1]:.1f} x {ext[2]:.1f} mm, watertight={m.is_watertight}")
    return errs


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("stl", nargs="+")
    ap.add_argument("--max-height", type=float, required=True)
    a = ap.parse_args()
    failed = False
    for p in a.stl:
        for e in check(p, a.max_height):
            print(f"  FAIL: {e}")
            failed = True
    print("FAIL" if failed else "PASS")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
