"""Blender 5.0: change one control, measure the assembly, restore on exit."""
import bpy
from mathutils import Vector

KEY, START, AXIS, VALUES, LOCKED = ('bench_height', 0.9, 2, [0.75, 0.8, 0.85, 0.9, 0.95, 1.0, 0.9], '左台踢脚')
MOVING = [
    '左台面',
    '水槽边框',
    '水槽盆体',
    '龙头出水嘴',
    '水槽排水盖',
    '烧杯',
    '试管架',
]
MOVING.append("行程标识")
objects = bpy.context.scene.objects
root = objects.get("Lab_Root")

def report(label, passed):
    print(("PASS " if passed else "FAIL ") + label)
    return passed

def apply(value):
    root[KEY] = float(value)
    root.update_tag()
    bpy.context.view_layer.update()

def positions():
    return {name: objects[name].matrix_world.translation.copy() for name in MOVING}

def test():
    initial = root[KEY]
    try:
        apply(START)
        base = positions()
        locked = objects[LOCKED].matrix_world.copy()
        for value in VALUES:
            apply(value)
            signal = objects['行程标识']
            anchor = signal.constraints.get('贴合工作面')
            if anchor is None or anchor.mute or not signal.active_material:
                return False
            group = next((node for node in signal.active_material.node_tree.nodes if node.type=='GROUP'), None)
            if not group or abs(group.inputs[0].default_value - (value-min(VALUES))/(max(VALUES)-min(VALUES))) > .0001:
                return False
            delta = Vector((0, 0, 0))
            delta[AXIS] = value - START
            if objects[LOCKED].matrix_world != locked:
                return False
            for name, point in positions().items():
                if (point - base[name] - delta).length > 0.0001:
                    return False
        return True
    finally:
        apply(initial)

ready = report("objects", root is not None and all(name in objects for name in MOVING + [LOCKED]))
passed = report("parameters", ready and KEY in root and test())
packed = report("packed-resources", not bpy.utils.blend_paths(packed=False))
if not (ready and passed and packed):
    raise SystemExit(1)
