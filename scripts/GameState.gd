extends Node
## Globální stav hry: místnost, příznaky (flags), inventář, ukládání.

const SAVE_PATH := "user://save.json"

var room: String = "dvorek"
var flags: Dictionary = {}
var inventory: Array = []
var saved_pos: Array = [100, 400]


func reset() -> void:
	room = "dvorek"
	flags = {}
	inventory = []
	saved_pos = [100, 400]


func has_flag(f: String) -> bool:
	return bool(flags.get(f, false))


func set_flag(f: String, v: bool = true) -> void:
	flags[f] = v


func has_item(i: String) -> bool:
	return inventory.has(i)


func add_item(i: String) -> void:
	if not inventory.has(i):
		inventory.append(i)


func remove_item(i: String) -> void:
	inventory.erase(i)


## Podmínky: "flag", "!flag", "item:klic", "!item:klic". Prázdný řetězec = vždy true.
func check(cond: String) -> bool:
	if cond == "":
		return true
	var neg := cond.begins_with("!")
	if neg:
		cond = cond.substr(1)
	var r: bool
	if cond.begins_with("item:"):
		r = has_item(cond.substr(5))
	else:
		r = has_flag(cond)
	return r != neg


func load_json(path: String) -> Variant:
	var f := FileAccess.open(path, FileAccess.READ)
	if f == null:
		push_error("Nelze otevřít " + path)
		return {}
	var data = JSON.parse_string(f.get_as_text())
	if data == null:
		push_error("Chybný JSON: " + path)
		return {}
	return data


func save_game(pos: Vector2) -> void:
	var f := FileAccess.open(SAVE_PATH, FileAccess.WRITE)
	if f == null:
		return
	f.store_string(JSON.stringify({
		"room": room, "flags": flags, "inventory": inventory, "pos": [pos.x, pos.y]
	}))


func load_game() -> bool:
	if not FileAccess.file_exists(SAVE_PATH):
		return false
	var f := FileAccess.open(SAVE_PATH, FileAccess.READ)
	var d = JSON.parse_string(f.get_as_text())
	if typeof(d) != TYPE_DICTIONARY:
		return false
	room = d.get("room", "dvorek")
	flags = d.get("flags", {})
	inventory = d.get("inventory", [])
	saved_pos = d.get("pos", [100, 400])
	return true
