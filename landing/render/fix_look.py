"""Repair the hand materials made by handlib.material() before 2026-11-22: the colour/AO Mix node was
wired through its *float* sockets (inputs["A"] picks the float one), so every hand rendered default grey.
Wire the colour sockets instead, with the intended colour (kept in material.diffuse_color)."""
import bpy


def sock(coll, ident):
    return next((s for s in coll if s.identifier == ident), None)


def fix_materials():
    fixed = 0
    for m in bpy.data.materials:
        if not m.use_nodes or not m.node_tree:
            continue
        nt = m.node_tree
        bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
        mix = next((n for n in nt.nodes if n.type == "MIX" and n.blend_type == "MULTIPLY"), None)
        sep = next((n for n in nt.nodes if n.type in ("SEPCOLOR", "SEPARATE_COLOR")), None)
        if not (bsdf and mix and sep):
            continue
        mix.data_type = "RGBA"
        a, b, out = sock(mix.inputs, "A_Color"), sock(mix.inputs, "B_Color"), sock(mix.outputs, "Result_Color")
        if not (a and b and out):
            continue
        a.default_value = m.diffuse_color
        for l in list(nt.links):
            if l.to_node == mix and l.to_socket.identifier in ("A_Float", "B_Float", "B_Color"):
                nt.links.remove(l)
            elif l.from_node == mix and l.to_socket == bsdf.inputs["Base Color"]:
                nt.links.remove(l)
        nt.links.new(sep.outputs["Red"], b)
        nt.links.new(out, bsdf.inputs["Base Color"])
        fixed += 1
    return fixed


if __name__ == "__main__":
    n = fix_materials()
    print("FIXED", n, bpy.data.filepath)
    if n:
        bpy.ops.wm.save_mainfile()
