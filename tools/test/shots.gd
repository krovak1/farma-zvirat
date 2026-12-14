extends Node
func _ready():
	var main = load("res://scenes/Main.tscn").instantiate()
	add_child(main)
	await get_tree().process_frame
	var g = preload("res://scripts/Honicka.gd").new()
	g.main = main; g.mode = "game"
	main.add_child(g)
	var t := 0.0
	var shots := [1.0, 8.5, 12.0, 15.0]
	var i := 0
	while i < shots.size():
		await get_tree().create_timer(0.1).timeout
		t += 0.1
		if g.state == "play" and g.rig_active and int(t * 10) % 7 == 0 and g.hp > 6:
			g.ammo = 8; g._shoot(g._rig_rect().get_center())
		if t >= shots[i]:
			get_viewport().get_texture().get_image().save_png("/tmp/gt/shot_%d.png" % i)
			i += 1
	g.queue_free()
	for m in ["chycen", "utek"]:
		var c = preload("res://scripts/Honicka.gd").new()
		c.main = main; c.mode = m
		main.add_child(c)
		await get_tree().create_timer(4.0).timeout
		get_viewport().get_texture().get_image().save_png("/tmp/gt/cut_%s.png" % m)
		c.queue_free()
	get_tree().quit()
