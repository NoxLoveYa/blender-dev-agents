"""Use --factory-startup, no input file. Exercises the checker on synthetic geometry."""
import contextlib
import io
import json
import math
from pathlib import Path
import runpy

import bpy

run = runpy.run_path(str(Path(__file__).with_name("sweep.py")))["run"]
bpy.ops.mesh.primitive_cube_add()
obj = bpy.context.object
obj.shape_key_add(name="Basis")
a = obj.shape_key_add(name="A")
b = obj.shape_key_add(name="B")
for key in (a, b):
    for v in key.data:
        v.co.z *= 0.5
a.value = 0.25
b.value = 0.0
out = io.StringIO()
with contextlib.redirect_stdout(out):
    try:
        run(obj.name, ["A", "B"], 2)
    except ValueError as exc:
        assert "flagged cases" in str(exc)
    else:
        raise AssertionError("Missed collapse at A=B=1")
assert '"flagged": 1' in out.getvalue()
assert (a.value, b.value) == (0.25, 0)
fix = obj.shape_key_add(name="Residual", from_mix=False)
for v in fix.data:
    v.co.z *= 1.5
driver = fix.driver_add("value").driver
for name, key in (("x", a), ("y", b)):
    var = driver.variables.new()
    var.name = name
    target = var.targets[0]
    target.id_type = 'KEY'
    target.id = obj.data.shape_keys
    target.data_path = key.path_from_id("value")
driver.expression = "x*y"
out = io.StringIO()
with contextlib.redirect_stdout(out):
    run(obj.name, ["A", "B"], 3)
cases = [json.loads(line[5:]) for line in out.getvalue().splitlines() if line.startswith("CASE ")]
assert any(c["values"] == [0.5, 0.5] for c in cases)
for case in cases:
    assert math.isclose(case["driven"]["Residual"], math.prod(case["values"]), abs_tol=1e-6)
assert (a.value, b.value, fix.value) == (0.25, 0, 0)
a.value = b.value = 1.0
out = io.StringIO()
with contextlib.redirect_stdout(out):
    run(obj.name, ["A", "B"], 2)
assert '"max_single_displacement": {"A": 0.0, "B": 0.0}' in out.getvalue()
idle = obj.shape_key_add(name="Idle", from_mix=False)
idle.value = 0.0
b.value = 0.0
with contextlib.redirect_stdout(out):
    try:
        run(obj.name, ["Idle", "A"], 2)
    except ValueError as exc:
        assert "unresponsive" in str(exc)
    else:
        raise AssertionError("Missed inactive key")
assert '"inactive": ["Idle"]' in out.getvalue()
try:
    run(obj.name, ["A", "A"], 2)
except ValueError as exc:
    assert "distinct" in str(exc)
else:
    raise AssertionError("Accepted duplicate keys")
mesh = bpy.data.meshes.new("crossing")
mesh.from_pydata([(-1, -1, 0), (1, -1, 0), (0, 1, 0), (0, 0, -1), (0, 0, 1), (1, 0, 1)],
                 [], [(0, 1, 2), (3, 4, 5)])
ob = bpy.data.objects.new("crossing", mesh)
bpy.context.collection.objects.link(ob)
bpy.context.view_layer.update()
assert run.__globals__["measure"](ob)[2]["overlaps"] == 1
print("Mixed collapse, driven repair, restore, duplicate selection and crossing passed.")
