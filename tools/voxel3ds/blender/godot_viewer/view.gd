extends Node3D
# Opens a map or a prop written by map_to_glb.py / make_props.py: godot --path . -- FILE.glb [--shot OUT.png]
# Drag with the left button to turn, the wheel to zoom, right button to move, L for the sun and its shadows on or off.
var cam := Camera3D.new()
var sun := DirectionalLight3D.new()
var env := WorldEnvironment.new()
var mid := Vector3.ZERO
var yaw := 0.0
var pitch := 40.0
var dist := 20.0
var shot := ""

func _ready() -> void:
	var a := OS.get_cmdline_user_args()
	if a.is_empty():
		print("give a .glb file after --")
		get_tree().quit(1)
		return
	var doc := GLTFDocument.new()
	var st := GLTFState.new()
	var err := doc.append_from_file(a[0], st)
	if err != OK:
		print("cannot open ", a[0], ": ", err)
		get_tree().quit(1)
		return
	var scene := doc.generate_scene(st)
	add_child(scene)
	var box := AABB()
	var first := true
	for m in scene.find_children("*", "MeshInstance3D", true, false):
		var b: AABB = m.global_transform * m.get_aabb()
		box = b if first else box.merge(b)
		first = false
		for s in m.mesh.get_surface_count():
			var mat: BaseMaterial3D = m.mesh.surface_get_material(s)
			if mat:
				mat.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
				mat.vertex_color_use_as_albedo = true
	mid = box.get_center()
	dist = box.size.length() * 0.75
	add_child(cam)
	sun.shadow_enabled = true
	sun.light_energy = 1.1
	sun.rotation_degrees = Vector3(-50, -35, 0)
	add_child(sun)
	var e := Environment.new()
	e.background_mode = Environment.BG_COLOR
	e.background_color = Color(0.45, 0.65, 0.95)
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.ambient_light_color = Color.WHITE
	e.ambient_light_energy = 0.8
	env.environment = e
	add_child(env)
	for i in range(1, a.size()):
		if a[i] == "--shot":
			shot = a[i + 1]
		if a[i] == "--dist":
			dist = float(a[i + 1])
		if a[i] == "--yaw":
			yaw = float(a[i + 1])
		if a[i] == "--pitch":
			pitch = float(a[i + 1])
	_place()
	print("box ", box)
	if shot != "":
		for i in 5:
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(shot)
		get_tree().quit()

func _place() -> void:
	var r := deg_to_rad(pitch)
	var y := deg_to_rad(yaw)
	cam.position = mid + Vector3(sin(y) * cos(r), sin(r), cos(y) * cos(r)) * dist
	cam.look_at(mid)
	cam.far = 500.0

func _unhandled_input(ev: InputEvent) -> void:
	if ev is InputEventMouseMotion and ev.button_mask & MOUSE_BUTTON_MASK_LEFT:
		yaw -= ev.relative.x * 0.3
		pitch = clampf(pitch + ev.relative.y * 0.3, 5.0, 89.0)
		_place()
	elif ev is InputEventMouseMotion and ev.button_mask & MOUSE_BUTTON_MASK_RIGHT:
		mid += (cam.basis.x * -ev.relative.x + cam.basis.y * ev.relative.y) * dist * 0.001
		_place()
	elif ev is InputEventMouseButton and ev.pressed and ev.button_index == MOUSE_BUTTON_WHEEL_UP:
		dist *= 0.9
		_place()
	elif ev is InputEventMouseButton and ev.pressed and ev.button_index == MOUSE_BUTTON_WHEEL_DOWN:
		dist *= 1.1
		_place()
	elif ev is InputEventKey and ev.pressed and ev.keycode == KEY_L:
		sun.visible = not sun.visible
