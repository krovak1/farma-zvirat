extends Node
var main
func _ready():
	var sc = load("res://scenes/Main.tscn") if ResourceLoader.exists("res://scenes/Main.tscn") else null
	print("scene:", sc)
	main = sc.instantiate()
	add_child(main)
	await get_tree().process_frame
	var g = preload("res://scripts/Honicka.gd").new()
	g.main = main; g.mode = "game"
	main.add_child(g)
	var res := []
	g.finished.connect(func(w): res.append(w))
	var n := 0
	while res.is_empty() and n < 2500:
		await get_tree().create_timer(0.02).timeout
		n += 1
		if not res.is_empty(): break
		if g.state == "play" and g.rig_active and n % 5 == 0:
			g.ammo = 8
			var r: Rect2 = g._rig_rect()
			g._shoot(r.get_center())
	print("win=", res, " score=", g.score if is_instance_valid(g) else "freed", " n=", n)
	for m in ["chycen","utek"]:
		var c = preload("res://scripts/Honicka.gd").new()
		c.main = main; c.mode = m
		main.add_child(c)
		var d := []
		c.finished.connect(func(w): d.append(w))
		var k := 0
		while d.is_empty() and k < 800:
			await get_tree().create_timer(0.02).timeout; k += 1
			if k == 20 and is_instance_valid(c): c.state_t = 99.0
		print(m, " done ", d, " k=", k)
	get_tree().quit()
