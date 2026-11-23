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


def look_pass(scene, world_scale=0.4, light_size=0.45, light_gain=0.6):
    """Render-time look for the hands: fine surface grain (procedural bump), deeper contact shadows,
    a matte black Ability shell, smaller/stronger key lights and a dimmer environment.
    Applied by setup_render.py; it only touches materials that use a hand ORM texture."""
    done = 0
    for m in bpy.data.materials:
        if not m.use_nodes or m.get("_look"):
            continue
        nt = m.node_tree
        tex = next((n for n in nt.nodes if n.type == "TEX_IMAGE" and n.image and "_orm" in n.image.name), None)
        bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if not (tex and bsdf):
            continue
        name = m.name.lower()
        # Fine grain: object-space noise -> bump. Shells get a soft plastic grain, rubber a coarser one.
        coord = nt.nodes.new("ShaderNodeTexCoord")
        noise = nt.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 260 if "rubber" in name else 520
        noise.inputs["Detail"].default_value = 6
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = .22 if "rubber" in name else .12
        bump.inputs["Distance"].default_value = .0004
        nt.links.new(coord.outputs["Object"], noise.inputs["Vector"])
        nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
        # Deeper grooves: full-strength baked AO.
        for n in nt.nodes:
            if n.type == "MIX" and n.blend_type == "MULTIPLY":
                n.inputs["Factor"].default_value = 1.0
        # Premium black for the Ability Hand: piano-black lacquered shell, dark anodised metal for the
        # wrist/inner parts, matte black rubber tips. (Matte grey-black read as cheap and washed out.)
        if name.startswith("ability"):
            mix_a = next((sk for n in nt.nodes if n.type == "MIX" for sk in n.inputs if sk.identifier == "A_Color"), None)
            rough = next((n for n in nt.nodes if n.type == "MATH" and n.operation == "MULTIPLY"), None)
            if "shell" in name:
                base, metal, r, coat, coat_r = (.005, .0055, .007, 1), 0.0, .32, 1.0, .05
            elif "dark" in name:
                base, metal, r, coat, coat_r = (.008, .0085, .01, 1), .15, .45, .6, .15
            else:                                   # rubber
                base, metal, r, coat, coat_r = (.003, .003, .0035, 1), 0.0, .5, .35, .3
            if mix_a:
                mix_a.default_value = base
            bsdf.inputs["Metallic"].default_value = metal
            bsdf.inputs["Coat Weight"].default_value = coat
            bsdf.inputs["Coat Roughness"].default_value = coat_r
            if rough:
                rough.inputs[1].default_value = r
        m["_look"] = True
        done += 1
    if scene.world and scene.world.node_tree and not scene.world.get("_look"):
        for n in scene.world.node_tree.nodes:
            if n.type == "BACKGROUND" and not n.inputs["Strength"].is_linked:
                anim = scene.world.node_tree.animation_data
                if anim and anim.action:
                    continue                      # keyed (e.g. the lineup dim): leave it
                n.inputs["Strength"].default_value *= world_scale
        scene.world["_look"] = True
    for o in scene.objects:
        if o.type == "LIGHT" and o.data.type == "AREA" and not o.data.get("_look"):
            o.data.size *= light_size
            if not (o.data.animation_data and o.data.animation_data.action):
                o.data.energy *= light_gain
            o.data["_look"] = True
    return done


def motion_end(scene, tail=6):
    """Last frame where anything keyed still changes (objects, cameras, shape keys, shader values),
    plus a short tail. Frames after that are an identical hold; the website holds the last frame."""
    curves = []
    for act in bpy.data.actions:
        layers = getattr(act, "layers", None)
        if layers:
            for layer in layers:
                for strip in layer.strips:
                    for bag in strip.channelbags:
                        curves += list(bag.fcurves)
        elif getattr(act, "fcurves", None):
            curves += list(act.fcurves)
    start, end = scene.frame_start, scene.frame_end
    for f in range(end, start, -1):
        if any(abs(c.evaluate(f) - c.evaluate(f - 1)) > 1e-5 for c in curves):
            return min(end, f + tail)
    return end
