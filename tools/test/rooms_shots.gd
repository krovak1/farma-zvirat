extends Node
func _ready():
	var main = load("res://scenes/Main.tscn").instantiate()
	add_child(main)
	await get_tree().process_frame
	main.menu_layer.visible = false
	main.started = true
	await main.enter_room("sklep", [500, 440], false)
	await get_tree().create_timer(1.5).timeout
	get_viewport().get_texture().get_image().save_png("/tmp/gt/q_0.png")
	await get_tree().create_timer(6.0).timeout
	get_viewport().get_texture().get_image().save_png("/tmp/gt/q_1.png")
	get_tree().quit()
