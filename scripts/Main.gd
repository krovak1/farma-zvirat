extends Control
## Jednoduchý point-and-click engine řízený daty (data/*.json).
## Levé tlačítko = použít / jít, pravé = prohlédnout. Klik na předmět v inventáři ho vybere.

const W := 960
const H := 600
const STAGE_H := 470
const WALK_SPEED := 200.0
const STRIDE := 11.5  # vzdálenost na jeden snímek chůze

class Stage extends Control:
	var main
	func _draw() -> void:
		if main:
			main.draw_stage(self)

signal advance
signal arrived
signal dialog_choice(idx: int)

var rooms: Dictionary = {}
var items: Dictionary = {}
var dialogs: Dictionary = {}

var room_id := ""
var room: Dictionary = {}
var player_pos := Vector2(100, 400)
var player_target := Vector2(100, 400)
var walking := false
var facing := 1
var walk_t := 0.0
var walk_dist := 0.0
var anim_t := 0.0
var cloud_x := 0.0
var _tex_cache: Dictionary = {}
var busy := false
var click_token := 0
var selected_item := ""
var hover_text := ""
var debug := false
var waiting_text := false
var game_over := false
var _room_switched := false

var stage: Stage
var speech_panel: PanelContainer
var speech_label: RichTextLabel
var hover_label: Label
var inv_box: HBoxContainer
var inv_scroll: ScrollContainer
var inv_prev_count := 0
var choice_box: VBoxContainer
var choice_panel: PanelContainer
var bottom: Panel
var voice_on := true
var voice_player: AudioStreamPlayer
var voice_btn: Button
var music_player: AudioStreamPlayer
var sfx_players: Array = []
var _sfx_cache: Dictionary = {}
var music_on := true
var music_track := ""
var set_music: CheckButton
const MUSIC_VOL := -14.0   # decentní hudba v pozadí (dB)
const MUSIC_BY_ROOM := {"dvorek": "farma", "stodola": "farma", "rozcesti": "farma", "kaple": "farma", "mlyn": "farma",
	"kancelar": "interier", "chlev": "interier", "sypka": "interier", "hospoda": "interier", "sklep": "interier",
	"sklipek": "interier", "mlynv": "interier", "snem": "snem"}
const VERSION := "2.2.0"
const SETTINGS_PATH := "user://settings.cfg"
var started := false
var menu_layer: Control
var menu_main: VBoxContainer
var menu_settings: VBoxContainer
var menu_about: VBoxContainer
var btn_resume: Button
var btn_continue: Button
var set_voice: CheckButton
var set_full: CheckButton
var set_vol: HSlider
var outro_data: Dictionary = {}
var outro_layer: Control
var outro_active := false
var _outro_skip := false
var _outro_done := false
signal outro_advance
var look_btn: Button
var look_mode := false   # dotykové ovládání: další klepnutí = prohlédnout (jako pravé tlačítko)
var tts_voices: PackedStringArray = PackedStringArray()
var voices_cfg: Dictionary = {}
var _voice_warned := false


func _ready() -> void:
	rooms = GameState.load_json("res://data/rooms.json")
	items = GameState.load_json("res://data/items.json")
	dialogs = GameState.load_json("res://data/dialogs.json")
	voices_cfg = GameState.load_json("res://data/voices.json")
	outro_data = GameState.load_json("res://data/outro.json")
	_build_ui()
	_build_menu()
	_load_settings()
	voice_player = AudioStreamPlayer.new()
	add_child(voice_player)
	music_player = AudioStreamPlayer.new()
	music_player.volume_db = MUSIC_VOL
	add_child(music_player)
	for i in 4:
		var sp := AudioStreamPlayer.new()
		add_child(sp)
		sfx_players.append(sp)
	if DisplayServer.has_feature(DisplayServer.FEATURE_TEXT_TO_SPEECH):
		tts_voices = DisplayServer.tts_get_voices_for_language("cs")
	_show_menu()


# ---------------------------------------------------------------- UI

func _build_ui() -> void:
	stage = Stage.new()
	stage.main = self
	stage.position = Vector2.ZERO
	stage.size = Vector2(W, STAGE_H)
	stage.clip_contents = true
	stage.mouse_filter = Control.MOUSE_FILTER_STOP
	stage.gui_input.connect(_on_stage_input)
	add_child(stage)

	bottom = Panel.new()
	bottom.position = Vector2(0, STAGE_H)
	bottom.size = Vector2(W, H - STAGE_H)
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color("#2b2019")
	sb.border_color = Color("#d9a441")
	sb.border_width_top = 3
	sb.shadow_color = Color(0, 0, 0, 0.5)
	sb.shadow_size = 8
	bottom.add_theme_stylebox_override("panel", sb)
	add_child(bottom)

	hover_label = Label.new()
	hover_label.position = Vector2(12, 6)
	hover_label.size = Vector2(450, 26)
	hover_label.add_theme_color_override("font_color", Color("#f5e6c4"))
	hover_label.add_theme_font_size_override("font_size", 16)
	bottom.add_child(hover_label)

	inv_scroll = ScrollContainer.new()
	inv_scroll.position = Vector2(34, 34)
	inv_scroll.size = Vector2(W - 68, H - STAGE_H - 38)
	inv_scroll.vertical_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	inv_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_SHOW_NEVER
	inv_scroll.mouse_filter = Control.MOUSE_FILTER_PASS
	bottom.add_child(inv_scroll)
	inv_box = HBoxContainer.new()
	inv_box.add_theme_constant_override("separation", 6)
	inv_scroll.add_child(inv_box)
	for side in [-1, 1]:
		var ab := Button.new()
		ab.text = "◀" if side < 0 else "▶"
		ab.position = Vector2(4 if side < 0 else W - 30, 40)
		ab.size = Vector2(26, 78)
		ab.pressed.connect(_inv_scroll_by.bind(side * 280))
		_style_button(ab)
		bottom.add_child(ab)


	voice_btn = Button.new()
	voice_btn.text = "Hlas: ano"
	voice_btn.position = Vector2(W - 270, 4)
	voice_btn.pressed.connect(_on_voice_toggle)
	_style_button(voice_btn)
	bottom.add_child(voice_btn)
	var hint_b := Button.new()
	hint_b.text = "Nápověda"
	hint_b.position = Vector2(W - 590, 4)
	hint_b.pressed.connect(_on_hint)
	_style_button(hint_b)
	bottom.add_child(hint_b)
	var menu_b := Button.new()
	menu_b.text = "Menu"
	menu_b.position = Vector2(W - 480, 4)
	menu_b.pressed.connect(_show_menu)
	_style_button(menu_b)
	bottom.add_child(menu_b)
	look_btn = Button.new()
	look_btn.text = "Prohlédnout"
	look_btn.position = Vector2(W - 400, 4)
	look_btn.pressed.connect(_on_look_toggle)
	_style_button(look_btn)
	look_btn.visible = OS.has_feature("android") or OS.has_feature("ios") or DisplayServer.is_touchscreen_available()
	bottom.add_child(look_btn)
	var save_b := Button.new()
	save_b.text = "Uložit"
	save_b.position = Vector2(W - 170, 4)
	save_b.pressed.connect(_on_save)
	_style_button(save_b)
	bottom.add_child(save_b)
	var load_b := Button.new()
	load_b.text = "Načíst"
	load_b.position = Vector2(W - 90, 4)
	load_b.pressed.connect(_on_load)
	_style_button(load_b)
	bottom.add_child(load_b)

	speech_panel = PanelContainer.new()
	speech_panel.position = Vector2(40, 16)
	speech_panel.size = Vector2(880, 10)
	speech_panel.visible = false
	speech_panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var ssb := StyleBoxFlat.new()
	ssb.bg_color = Color(0.1, 0.07, 0.05, 0.9)
	ssb.border_color = Color("#d9a441")
	ssb.set_border_width_all(2)
	ssb.set_corner_radius_all(10)
	ssb.shadow_color = Color(0, 0, 0, 0.4)
	ssb.shadow_size = 6
	speech_panel.add_theme_stylebox_override("panel", ssb)
	add_child(speech_panel)
	var m := MarginContainer.new()
	m.add_theme_constant_override("margin_left", 14)
	m.add_theme_constant_override("margin_right", 14)
	m.add_theme_constant_override("margin_top", 10)
	m.add_theme_constant_override("margin_bottom", 10)
	m.mouse_filter = Control.MOUSE_FILTER_IGNORE
	speech_panel.add_child(m)
	speech_label = RichTextLabel.new()
	speech_label.bbcode_enabled = true
	speech_label.fit_content = true
	speech_label.scroll_active = false
	speech_label.custom_minimum_size = Vector2(850, 0)
	speech_label.mouse_filter = Control.MOUSE_FILTER_IGNORE
	m.add_child(speech_label)

	choice_panel = PanelContainer.new()
	choice_panel.visible = false
	var csb := StyleBoxFlat.new()
	csb.bg_color = Color(0.1, 0.07, 0.05, 0.96)
	csb.border_color = Color("#ffd166")
	csb.set_border_width_all(2)
	csb.set_corner_radius_all(8)
	choice_panel.add_theme_stylebox_override("panel", csb)
	add_child(choice_panel)
	var cm := MarginContainer.new()
	cm.add_theme_constant_override("margin_left", 14)
	cm.add_theme_constant_override("margin_right", 14)
	cm.add_theme_constant_override("margin_top", 10)
	cm.add_theme_constant_override("margin_bottom", 10)
	choice_panel.add_child(cm)
	choice_box = VBoxContainer.new()
	choice_box.add_theme_constant_override("separation", 6)
	cm.add_child(choice_box)


func _style_button(b: Button) -> void:
	for st in ["normal", "hover", "pressed"]:
		var sbx := StyleBoxFlat.new()
		sbx.bg_color = {"normal": Color("#4a3626"), "hover": Color("#6a4c33"), "pressed": Color("#8a6a3a")}[st]
		sbx.border_color = Color("#d9a441")
		sbx.set_border_width_all(1)
		sbx.set_corner_radius_all(6)
		sbx.content_margin_left = 10
		sbx.content_margin_right = 10
		sbx.content_margin_top = 4
		sbx.content_margin_bottom = 4
		b.add_theme_stylebox_override(st, sbx)
	b.add_theme_color_override("font_color", Color("#f5e6c4"))
	b.add_theme_color_override("font_hover_color", Color("#ffffff"))


func _refresh_inventory() -> void:
	for c in inv_box.get_children():
		inv_box.remove_child(c)
		c.queue_free()
	for id in GameState.inventory:
		inv_box.add_child(_make_slot(id))
	var n: int = GameState.inventory.size()
	if n > inv_prev_count:
		_inv_scroll_end.call_deferred()
	inv_prev_count = n


func _inv_scroll_end() -> void:
	await get_tree().process_frame
	await get_tree().process_frame
	inv_scroll.scroll_horizontal = int(inv_box.size.x)


func _inv_scroll_by(d: int) -> void:
	inv_scroll.scroll_horizontal = max(0, inv_scroll.scroll_horizontal + d)


func _make_slot(id: String) -> PanelContainer:
	var sel := (id == selected_item)
	var slot := PanelContainer.new()
	slot.custom_minimum_size = Vector2(88, 84)
	slot.mouse_filter = Control.MOUSE_FILTER_PASS
	var st := StyleBoxFlat.new()
	st.bg_color = Color("#5a4128") if sel else Color("#3a2b1f")
	st.border_color = Color("#ffd166") if sel else Color("#7a5a36")
	st.set_border_width_all(3 if sel else 1)
	st.set_corner_radius_all(8)
	st.content_margin_left = 4
	st.content_margin_right = 4
	st.content_margin_top = 3
	st.content_margin_bottom = 3
	slot.add_theme_stylebox_override("panel", st)
	var v := VBoxContainer.new()
	v.mouse_filter = Control.MOUSE_FILTER_IGNORE
	v.add_theme_constant_override("separation", 0)
	slot.add_child(v)
	var tex := TextureRect.new()
	tex.texture = get_tex("icon_" + id)
	tex.custom_minimum_size = Vector2(50, 50)
	tex.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	tex.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	tex.mouse_filter = Control.MOUSE_FILTER_IGNORE
	v.add_child(tex)
	var cap := Label.new()
	cap.text = str(items[id]["name"])
	cap.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	cap.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	cap.custom_minimum_size = Vector2(80, 26)
	cap.add_theme_font_size_override("font_size", 11)
	cap.add_theme_color_override("font_color", Color("#ffe9b0") if sel else Color("#e8d8b8"))
	cap.mouse_filter = Control.MOUSE_FILTER_IGNORE
	v.add_child(cap)
	slot.tooltip_text = str(items[id]["desc"])
	slot.gui_input.connect(_on_slot_input.bind(id))
	slot.mouse_entered.connect(_on_slot_hover.bind(id))
	slot.mouse_exited.connect(_on_slot_hover.bind(""))
	return slot


func _on_slot_hover(id: String) -> void:
	hover_text = str(items[id]["name"]) if id != "" else ""
	_refresh_hover()


func _on_slot_input(event: InputEvent, id: String) -> void:
	if event is InputEventMouseButton and event.pressed:
		if event.button_index == MOUSE_BUTTON_LEFT:
			_on_item_pressed(id)
		elif event.button_index == MOUSE_BUTTON_RIGHT:
			_on_item_input(event, id)


func _refresh_hover() -> void:
	var t := ""
	if selected_item != "":
		t = "Použít: " + str(items[selected_item]["name"])
		if hover_text != "":
			t += "  →  " + hover_text
	else:
		t = hover_text
	hover_label.text = t


func _on_item_pressed(id: String) -> void:
	if busy or game_over:
		return
	if look_mode:
		_look_off()
		await run_actions([{"say": items[id]["desc"]}])
		return
	if selected_item == "":
		selected_item = id
	elif selected_item == id:
		selected_item = ""
	else:
		var other := selected_item
		selected_item = ""
		var comb: Dictionary = items[other].get("combine", {})
		_refresh_inventory()
		_refresh_hover()
		if comb.has(id):
			await run_actions(comb[id])
		else:
			await run_actions([{"say": "To k sobě nepasuje."}])
		return
	_refresh_inventory()
	_refresh_hover()


func _on_item_input(event: InputEvent, id: String) -> void:
	if busy or game_over:
		return
	if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_RIGHT:
		await run_actions([{"say": items[id]["desc"]}])


func _on_look_toggle() -> void:
	look_mode = not look_mode
	look_btn.text = "Prohlédnout: ANO" if look_mode else "Prohlédnout"


func _look_off() -> void:
	look_mode = false
	look_btn.text = "Prohlédnout"


func _on_voice_toggle() -> void:
	voice_on = not voice_on
	voice_btn.text = "Hlas: ano" if voice_on else "Hlas: ne"
	if not voice_on:
		_stop_voice()


func _on_save() -> void:
	if busy or game_over:
		return
	GameState.save_game(player_pos)
	hover_label.text = "Hra uložena."


func _on_load() -> void:
	if busy:
		return
	if GameState.load_game():
		selected_item = ""
		game_over = false
		await enter_room(GameState.room, GameState.saved_pos, false)
	else:
		hover_label.text = "Žádná uložená hra."


# ---------------------------------------------------------------- vstup

func _input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.pressed and event.position.y > STAGE_H and not outro_active:
		if event.button_index == MOUSE_BUTTON_WHEEL_DOWN or event.button_index == MOUSE_BUTTON_WHEEL_RIGHT:
			_inv_scroll_by(120)
		elif event.button_index == MOUSE_BUTTON_WHEEL_UP or event.button_index == MOUSE_BUTTON_WHEEL_LEFT:
			_inv_scroll_by(-120)
	if outro_active:
		var skip: bool = (event is InputEventMouseButton and event.pressed) \
				or (event is InputEventKey and event.pressed and not event.echo \
				and (event.keycode == KEY_SPACE or event.keycode == KEY_ENTER or event.keycode == KEY_ESCAPE))
		if skip:
			get_viewport().set_input_as_handled()
			_outro_skip = true
			outro_advance.emit()
		return
	if event is InputEventKey and event.pressed and not event.echo and event.keycode == KEY_ESCAPE:
		if menu_layer != null and menu_layer.visible:
			if started:
				menu_layer.visible = false
		elif started and not busy:
			_show_menu()
		get_viewport().set_input_as_handled()
		return
	if menu_layer != null and menu_layer.visible:
		return
	if waiting_text:
		var go := false
		if event is InputEventMouseButton and event.pressed:
			go = true
		elif event is InputEventKey and event.pressed and not event.echo \
				and (event.keycode == KEY_SPACE or event.keycode == KEY_ENTER):
			go = true
		if go:
			get_viewport().set_input_as_handled()
			advance.emit()
		return
	if choice_panel != null and choice_panel.visible and event is InputEventKey and event.pressed and not event.echo:
		var n: int = event.keycode - KEY_1
		if n >= 0 and n < choice_box.get_child_count():
			dialog_choice.emit(n)
		return
	if event is InputEventKey and event.pressed and not event.echo and event.keycode == KEY_F1:
		debug = not debug
		stage.queue_redraw()


func _on_stage_input(event: InputEvent) -> void:
	if busy or game_over:
		return
	if event is InputEventMouseMotion:
		var h := hotspot_at(event.position)
		hover_text = "" if h.is_empty() else str(h["name"])
		_refresh_hover()
	elif event is InputEventMouseButton and event.pressed:
		if event.button_index == MOUSE_BUTTON_LEFT:
			var look := look_mode
			_look_off()
			_on_click(event.position, look)
		elif event.button_index == MOUSE_BUTTON_RIGHT:
			_on_click(event.position, true)


func hotspot_at(pos: Vector2) -> Dictionary:
	var hs: Array = room.get("hotspots", [])
	for i in range(hs.size() - 1, -1, -1):
		var h: Dictionary = hs[i]
		if GameState.has_flag("hid_" + str(h["id"])):
			continue
		if not GameState.check(h.get("if", "")):
			continue
		var r: Array = h["rect"]
		if Rect2(r[0], r[1], r[2], r[3]).has_point(pos):
			return h
	return {}


func _clamp_walk(p: Vector2) -> Vector2:
	var w: Array = room.get("walk", [20, 330, 940, 460])
	return Vector2(clampf(p.x, w[0], w[2]), clampf(p.y, w[1], w[3]))


func _on_click(pos: Vector2, right: bool) -> void:
	click_token += 1
	var token := click_token
	var h := hotspot_at(pos)
	if right:
		if not h.is_empty():
			await run_actions(h.get("look", [{"say": "Nic zvláštního."}]))
		return
	if h.is_empty():
		await walk_to(_clamp_walk(pos))
		return
	var tgt := _clamp_walk(pos)
	if h.has("walk_to"):
		tgt = Vector2(h["walk_to"][0], h["walk_to"][1])
	await walk_to(tgt)
	if token != click_token:
		return
	var acts: Array
	if selected_item != "":
		var ui: Dictionary = h.get("use_item", {})
		acts = ui.get(selected_item, [{"say": "To nejde. Aspoň ne takhle."}])
		selected_item = ""
		_refresh_inventory()
		_refresh_hover()
	elif h.has("use"):
		acts = h["use"]
	else:
		acts = h.get("look", [{"say": "S tím nic nenadělám."}])
	await run_actions(acts)


# ---------------------------------------------------------------- pohyb

func walk_to(target: Vector2) -> void:
	player_target = target
	if player_pos.distance_to(target) < 3.0:
		return
	walking = true
	await arrived


func _process(delta: float) -> void:
	anim_t += delta
	cloud_x = fmod(cloud_x + 7.0 * delta, 960.0)
	if walking:
		walk_t += delta
		var d := player_target - player_pos
		var step := WALK_SPEED * delta
		if d.length() <= step:
			player_pos = player_target
			walking = false
			arrived.emit()
		else:
			player_pos += d.normalized() * step
			walk_dist += step
			if absf(d.x) > 1.0:
				facing = 1 if d.x > 0.0 else -1
	stage.queue_redraw()


func get_tex(n: String) -> Texture2D:
	if _tex_cache.has(n):
		return _tex_cache[n]
	var path := "res://art/%s.png" % n
	var t: Texture2D = null
	if ResourceLoader.exists(path):
		t = load(path)
	elif FileAccess.file_exists(path):
		var img := Image.load_from_file(path)
		if img != null:
			t = ImageTexture.create_from_image(img)
	_tex_cache[n] = t
	return t


# ---------------------------------------------------------------- místnosti

func enter_room(id: String, at = null, run_enter: bool = true) -> void:
	room_id = id
	GameState.room = id
	room = rooms[id]
	play_music(str(MUSIC_BY_ROOM.get(id, "farma")))
	var s: Array = at if at != null else room.get("start", [100, 400])
	player_pos = Vector2(s[0], s[1])
	player_target = player_pos
	walking = false
	hover_text = ""
	_refresh_hover()
	_refresh_inventory()
	stage.queue_redraw()
	if run_enter and room.has("on_enter"):
		await run_actions(room["on_enter"])


# ---------------------------------------------------------------- akce

func run_actions(actions: Array) -> void:
	var was_busy := busy
	if not was_busy:
		_room_switched = false
	busy = true
	for a in actions:
		if game_over or _room_switched:
			break
		await _run_action(a)
	busy = was_busy


func _run_action(a: Dictionary) -> void:
	if a.has("say"):
		await say(str(a.get("who", "Venda")), str(a["say"]))
	elif a.has("set"):
		GameState.set_flag(a["set"])
	elif a.has("unset"):
		GameState.set_flag(a["unset"], false)
	elif a.has("give"):
		GameState.add_item(a["give"])
		_refresh_inventory()
		stage.queue_redraw()
		await say("", "Získal jsem: " + str(items[a["give"]]["name"]) + ".")
	elif a.has("take_away"):
		GameState.remove_item(a["take_away"])
		_refresh_inventory()
	elif a.has("hide"):
		GameState.set_flag("hid_" + str(a["hide"]))
		stage.queue_redraw()
	elif a.has("show"):
		GameState.set_flag("hid_" + str(a["show"]), false)
		stage.queue_redraw()
	elif a.has("if"):
		var branch := "then" if GameState.check(str(a["if"])) else "else"
		if a.has(branch):
			await run_actions(a[branch])
	elif a.has("goto"):
		await enter_room(str(a["goto"]), a.get("at", null))
		_room_switched = true
	elif a.has("dialog"):
		await run_dialog(str(a["dialog"]))
	elif a.has("walk"):
		await walk_to(Vector2(a["walk"][0], a["walk"][1]))
	elif a.has("minigame"):
		await _run_minigame(str(a["minigame"]))
	elif a.has("cutscene"):
		await _run_cutscene(str(a["cutscene"]))
	elif a.has("end"):
		await say("", str(a["end"]))
		game_over = true
		if a.has("ending"):
			await _play_outro(str(a["ending"]))


func say(who: String, text: String) -> void:
	var t: String
	if who == "":
		t = "[i]%s[/i]" % text
	else:
		var col := "#ffd166" if who == "Venda" else "#a8dadc"
		t = "[color=%s][b]%s:[/b][/color] %s" % [col, who, text]
	speech_label.text = t
	speech_panel.size = Vector2(880, 10)
	speech_panel.visible = true
	waiting_text = true
	_speak(who, text)
	await advance
	waiting_text = false
	_stop_voice()
	speech_panel.visible = false


# ---------------------------------------------------------------- dialogy

func run_dialog(id: String) -> void:
	var d: Dictionary = dialogs[id]
	var npc: String = d.get("npc", "???")
	var node_id: String = d.get("start", "start")
	while node_id != "end":
		var node: Dictionary = d["nodes"][node_id]
		if node.has("text"):
			await say(npc, str(node["text"]))
		var choices: Array = []
		for c in node.get("choices", []):
			if GameState.check(c.get("if", "")):
				choices.append(c)
		if choices.is_empty():
			break
		var idx: int = await _ask(choices)
		var ch: Dictionary = choices[idx]
		await say("Venda", str(ch["text"]))
		if ch.has("do"):
			await run_actions(ch["do"])
			if _room_switched or game_over:
				break
		node_id = str(ch.get("next", "end"))


func _ask(choices: Array) -> int:
	inv_box.visible = false
	hover_label.visible = false
	for c in choice_box.get_children():
		choice_box.remove_child(c)
		c.queue_free()
	choice_panel.visible = false
	for i in choices.size():
		var b := Button.new()
		b.text = "%d. %s" % [i + 1, choices[i]["text"]]
		b.alignment = HORIZONTAL_ALIGNMENT_LEFT
		b.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		b.custom_minimum_size = Vector2(W - 70, 0)
		b.add_theme_font_size_override("font_size", 17)
		b.pressed.connect(func(): dialog_choice.emit(i))
		choice_box.add_child(b)
	# panel se roztáhne podle obsahu a přilepí ke spodní hraně, takže se vždy vejdou všechny volby
	choice_panel.position = Vector2(16, 0)
	choice_panel.size = Vector2(W - 32, 0)
	choice_panel.modulate.a = 0.0
	choice_panel.visible = true
	await get_tree().process_frame
	await get_tree().process_frame
	choice_panel.size = Vector2(W - 32, 0)
	choice_panel.position = Vector2(16, maxf(8.0, H - 10.0 - choice_panel.size.y))
	choice_panel.modulate.a = 1.0
	var idx: int = await dialog_choice
	choice_panel.visible = false
	inv_box.visible = true
	hover_label.visible = true
	return idx


# ---------------------------------------------------------------- kreslení

func draw_stage(c: Control) -> void:
	if room.is_empty():
		return
	if room.has("bg_img"):
		_draw_painted(c)
	else:
		c.draw_rect(Rect2(0, 0, W, STAGE_H), Color(str(room.get("bg", "#000000"))))
		_draw_shapes(c, false)
		_draw_player_simple(c)
		_draw_shapes(c, true)
	if debug:
		for h in room.get("hotspots", []):
			var r: Array = h["rect"]
			c.draw_rect(Rect2(r[0], r[1], r[2], r[3]), Color(1, 0, 0, 0.8), false, 2.0)


func _draw_painted(c: Control) -> void:
	var t: Texture2D
	if room.has("sky_img"):
		t = get_tex(room["sky_img"])
		if t: c.draw_texture_rect(t, Rect2(0, 0, W, STAGE_H), false)
	if room.has("clouds_img"):
		t = get_tex(room["clouds_img"])
		if t:
			c.draw_texture_rect(t, Rect2(-cloud_x, 0, 960, 200), false)
			c.draw_texture_rect(t, Rect2(960 - cloud_x, 0, 960, 200), false)
	t = get_tex(room["bg_img"])
	if t: c.draw_texture_rect(t, Rect2(0, 0, W, STAGE_H), false)
	var behind: Array = []
	var front: Array = []
	for s in room.get("sprites", []):
		if not GameState.check(str(s.get("if", ""))):
			continue
		if float(s["y"]) <= player_pos.y:
			behind.append(s)
		else:
			front.append(s)
	for s in behind:
		_draw_sprite(c, s)
	_draw_player(c)
	for s in front:
		_draw_sprite(c, s)
	if room.has("fg_img"):
		t = get_tex(room["fg_img"])
		if t: c.draw_texture_rect(t, Rect2(0, 0, W, STAGE_H), false)


func _draw_sprite(c: Control, s: Dictionary) -> void:
	var frames: Array = s["frames"]
	var idx := 0
	if frames.size() > 1:
		idx = int(anim_t / float(s.get("period", 0.7))) % frames.size()
	var t := get_tex(str(frames[idx]))
	if t == null:
		return
	var flip: float = -1.0 if s.get("flip", false) else 1.0
	var sz := t.get_size() * 0.5
	c.draw_set_transform(Vector2(s["x"], s["y"]), 0.0, Vector2(flip, 1.0))
	c.draw_texture_rect(t, Rect2(-sz.x / 2.0, -sz.y, sz.x, sz.y), false)
	c.draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)


func _draw_player(c: Control) -> void:
	var sc := clampf(remap(player_pos.y, 335.0, 465.0, 0.84, 1.06), 0.7, 1.2)
	var sh := get_tex("shadow")
	c.draw_set_transform(player_pos, 0.0, Vector2(0.5 * sc, 0.5 * sc))
	if sh:
		c.draw_texture(sh, Vector2(-100, -30))
	var t: Texture2D
	if walking:
		t = get_tex("venda_walk_%d" % (int(walk_dist / STRIDE) % 8))
	else:
		var step := int(anim_t / 0.35) % 24
		if step == 11:
			t = get_tex("venda_idle3")
		else:
			t = get_tex("venda_idle" if (step / 4) % 2 == 0 else "venda_idle2")
	if t:
		c.draw_set_transform(player_pos, 0.0, Vector2(0.5 * sc * facing, 0.5 * sc))
		c.draw_texture(t, Vector2(-100, -308))
	c.draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)


func _draw_shapes(c: Control, fg: bool) -> void:
	for s in room.get("shapes", []):
		if bool(s.get("fg", false)) != fg:
			continue
		if not GameState.check(str(s.get("if", ""))):
			continue
		var col := Color(str(s.get("c", "#ffffff")))
		match s["t"]:
			"rect":
				c.draw_rect(Rect2(s["x"], s["y"], s["w"], s["h"]), col)
			"circle":
				c.draw_circle(Vector2(s["x"], s["y"]), s["r"], col)
			"line":
				c.draw_line(Vector2(s["x1"], s["y1"]), Vector2(s["x2"], s["y2"]), col, s.get("w", 2))
			"poly":
				var pts := PackedVector2Array()
				for p in s["p"]:
					pts.append(Vector2(p[0], p[1]))
				c.draw_colored_polygon(pts, col)


func _draw_player_simple(c: Control) -> void:
	var sc := clampf(remap(player_pos.y, 330.0, 470.0, 0.75, 1.1), 0.6, 1.2)
	var bob := 0.0
	if walking:
		bob = absf(sin(walk_t * 12.0)) * 4.0 * sc
	var p := player_pos
	c.draw_set_transform(p, 0.0, Vector2(1.0, 0.3))
	c.draw_circle(Vector2.ZERO, 24.0 * sc, Color(0, 0, 0, 0.3))
	c.draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
	c.draw_rect(Rect2(p.x - 13 * sc, p.y - 36 * sc - bob, 11 * sc, 36 * sc), Color("#264653"))
	c.draw_rect(Rect2(p.x + 2 * sc, p.y - 36 * sc + bob, 11 * sc, 36 * sc), Color("#264653"))
	c.draw_rect(Rect2(p.x - 17 * sc, p.y - 80 * sc - bob, 34 * sc, 46 * sc), Color("#e76f51"))
	c.draw_circle(Vector2(p.x, p.y - 94 * sc - bob), 15 * sc, Color("#f1c27d"))
	c.draw_rect(Rect2(p.x - 15 * sc, p.y - 112 * sc - bob, 30 * sc, 9 * sc), Color("#5c3d2e"))
	c.draw_circle(Vector2(p.x + 6 * sc * facing, p.y - 95 * sc - bob), 2.5 * sc, Color.BLACK)


# ---------------------------------------------------------------- dabing

# ---------------------------------------------------------------- hudba a zvuky

func _load_ogg(path: String, loop: bool) -> AudioStream:
	if not FileAccess.file_exists(path):
		return null
	var st := AudioStreamOggVorbis.load_from_buffer(FileAccess.get_file_as_bytes(path))
	if st != null:
		st.loop = loop
	return st


func play_music(track: String, force: bool = false) -> void:
	if track == music_track and music_player.playing and not force:
		return
	music_track = track
	if not music_on or track == "":
		music_player.stop()
		return
	var st := _load_ogg("res://audio/music/%s.ogg" % track, true)
	if st == null:
		return
	music_player.stream = st
	music_player.volume_db = MUSIC_VOL
	music_player.play()


func stop_music() -> void:
	music_player.stop()
	music_track = ""


func play_sfx(name: String) -> void:
	if not _sfx_cache.has(name):
		_sfx_cache[name] = _load_ogg("res://audio/sfx/%s.ogg" % name, false)
	var st: AudioStream = _sfx_cache[name]
	if st == null:
		return
	for sp in sfx_players:
		if not sp.playing:
			sp.stream = st
			sp.play()
			return
	sfx_players[0].stream = st
	sfx_players[0].play()


func _run_minigame(id: String) -> void:
	_stop_voice()
	speech_panel.visible = false
	play_music("honicka", true)
	var g := preload("res://scripts/Honicka.gd").new()
	g.main = self
	g.mode = "game"
	add_child(g)
	var won: bool = await g.finished
	GameState.set_flag("tractor_stopped", won)
	play_music("snem")


func _run_cutscene(id: String) -> void:
	_stop_voice()
	speech_panel.visible = false
	var g := preload("res://scripts/Honicka.gd").new()
	g.main = self
	g.mode = id
	add_child(g)
	await g.finished
	stop_music()


## ID řádku = prvních 10 znaků md5 z "kdo|text" (stejný výpočet má tools/dabing/lines.py).
func voice_id(who: String, text: String) -> String:
	return (who + "|" + text).md5_text().substr(0, 10)


func _load_voice(id: String) -> AudioStream:
	for ext in ["mp3", "ogg"]:
		var p := "res://audio/voice/%s.%s" % [id, ext]
		if ResourceLoader.exists(p):
			return load(p)
		if FileAccess.file_exists(p):
			var bytes := FileAccess.get_file_as_bytes(p)
			if ext == "mp3":
				var m := AudioStreamMP3.new()
				m.data = bytes
				return m
			return AudioStreamOggVorbis.load_from_buffer(bytes)
	return null


func _speak(who: String, text: String) -> void:
	if not voice_on:
		return
	var st := _load_voice(voice_id(who, text))
	if st != null:
		voice_player.stream = st
		voice_player.play()
		return
	if tts_voices.size() > 0:
		var cfg: Dictionary = voices_cfg.get(who, voices_cfg.get("", {}))
		var plain := text.replace("„", "").replace("“", "")
		DisplayServer.tts_speak(plain, tts_voices[0], 80, float(cfg.get("pitch", 1.0)), float(cfg.get("rate", 1.0)), 0, true)
		return
	if not _voice_warned:
		_voice_warned = true
		voice_btn.text = "Hlas: nedostupný"
		push_warning("Dabing: chybí audio/voice/%s.ogg a systém nemá český TTS hlas." % voice_id(who, text))


func _stop_voice() -> void:
	if voice_player != null:
		voice_player.stop()
	if tts_voices.size() > 0:
		DisplayServer.tts_stop()


# ---------------------------------------------------------------- úvodní menu

func _mk_menu_button(text: String, cb: Callable, parent: Control) -> Button:
	var b := Button.new()
	b.text = text
	b.custom_minimum_size = Vector2(300, 48)
	b.add_theme_font_size_override("font_size", 22)
	b.pressed.connect(cb)
	_style_button(b)
	parent.add_child(b)
	return b


func _mk_menu_label(text: String, size: int, col: Color, parent: Control) -> Label:
	var l := Label.new()
	l.text = text
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", col)
	l.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.9))
	l.add_theme_constant_override("outline_size", 6)
	parent.add_child(l)
	return l


func _build_menu() -> void:
	menu_layer = Control.new()
	menu_layer.position = Vector2.ZERO
	menu_layer.size = Vector2(W, H)
	menu_layer.mouse_filter = Control.MOUSE_FILTER_STOP
	add_child(menu_layer)
	var bg := TextureRect.new()
	bg.texture = get_tex("title")
	bg.position = Vector2.ZERO
	bg.size = Vector2(W, H)
	bg.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	bg.stretch_mode = TextureRect.STRETCH_SCALE
	bg.mouse_filter = Control.MOUSE_FILTER_IGNORE
	menu_layer.add_child(bg)
	var title_box := VBoxContainer.new()
	title_box.position = Vector2(40, 30)
	title_box.size = Vector2(880, 200)
	title_box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	menu_layer.add_child(title_box)
	_mk_menu_label("FARMA ZLATÝ KLAS", 64, Color("#ffd166"), title_box)
	_mk_menu_label("Detektivní adventura s černým humorem", 24, Color("#f5e6c4"), title_box)
	var ver := _mk_menu_label("Verze " + VERSION, 14, Color("#d8c9a3"), menu_layer)
	ver.position = Vector2(14, H - 28)

	menu_main = VBoxContainer.new()
	menu_main.position = Vector2(600, 250)
	menu_main.add_theme_constant_override("separation", 10)
	menu_layer.add_child(menu_main)
	btn_resume = _mk_menu_button("Zpět do hry", _on_menu_resume, menu_main)
	_mk_menu_button("Nová hra", _on_new_game, menu_main)
	btn_continue = _mk_menu_button("Načíst uloženou hru", _on_continue, menu_main)
	_mk_menu_button("Nastavení", _on_menu_settings, menu_main)
	_mk_menu_button("O hře", _on_menu_about, menu_main)
	if not OS.has_feature("web"):
		_mk_menu_button("Konec", _on_quit, menu_main)

	menu_settings = VBoxContainer.new()
	menu_settings.position = Vector2(560, 250)
	menu_settings.add_theme_constant_override("separation", 14)
	menu_settings.visible = false
	menu_layer.add_child(menu_settings)
	_mk_menu_label("Nastavení", 30, Color("#ffd166"), menu_settings)
	set_voice = CheckButton.new()
	set_voice.text = "Mluvené hlasy (dabing)"
	set_voice.button_pressed = true
	set_voice.add_theme_font_size_override("font_size", 20)
	set_voice.toggled.connect(_on_set_voice)
	menu_settings.add_child(set_voice)
	_mk_menu_label("Hlasitost", 20, Color("#f5e6c4"), menu_settings)
	set_music = CheckButton.new()
	set_music.text = "Hudba v pozadí"
	set_music.button_pressed = true
	set_music.add_theme_font_size_override("font_size", 20)
	set_music.toggled.connect(_on_set_music)
	menu_settings.add_child(set_music)
	set_vol = HSlider.new()
	set_vol.min_value = 0.0
	set_vol.max_value = 1.0
	set_vol.step = 0.05
	set_vol.value = 1.0
	set_vol.custom_minimum_size = Vector2(300, 24)
	set_vol.value_changed.connect(_on_set_vol)
	menu_settings.add_child(set_vol)
	set_full = CheckButton.new()
	set_full.text = "Celá obrazovka"
	set_full.add_theme_font_size_override("font_size", 20)
	set_full.toggled.connect(_on_set_full)
	menu_settings.add_child(set_full)
	_mk_menu_button("Zpět", _on_menu_back, menu_settings)

	menu_about = VBoxContainer.new()
	menu_about.position = Vector2(470, 160)
	menu_about.size = Vector2(440, 400)
	menu_about.add_theme_constant_override("separation", 12)
	menu_about.visible = false
	menu_layer.add_child(menu_about)
	_mk_menu_label("O hře", 30, Color("#ffd166"), menu_about)
	var info := RichTextLabel.new()
	info.bbcode_enabled = true
	info.fit_content = true
	info.scroll_active = false
	info.custom_minimum_size = Vector2(440, 0)
	info.add_theme_font_size_override("normal_font_size", 17)
	info.add_theme_color_override("default_color", Color("#f5e6c4"))
	info.text = "Inspektor Venda dostane hlášení o farmě, kde je všechno dokonalé. Moc dokonalé.\n\nOvládání: levé tlačítko = jít / použít, pravé = prohlédnout. Předmět v inventáři vybereš kliknutím a použiješ na věc ve scéně nebo na jiný předmět. V dialozích jdou volby i klávesami 1–4. Menu: Esc.\n\nOpen source (MIT) – Marek Chromý.\nPříběh i postavy jsou původní."
	menu_about.add_child(info)
	_mk_menu_button("Zpět", _on_menu_back, menu_about)
	menu_layer.visible = false


func _show_menu() -> void:
	if outro_active:
		return
	_stop_voice()
	if not started:
		play_music("farma")
	btn_resume.visible = started and not game_over
	btn_continue.disabled = not FileAccess.file_exists(GameState.SAVE_PATH)
	_on_menu_back()
	menu_layer.visible = true


func _on_menu_back() -> void:
	menu_main.visible = true
	menu_settings.visible = false
	menu_about.visible = false


func _on_menu_settings() -> void:
	menu_main.visible = false
	menu_settings.visible = true


func _on_menu_about() -> void:
	menu_main.visible = false
	menu_about.visible = true


func _on_menu_resume() -> void:
	menu_layer.visible = false


func _on_new_game() -> void:
	GameState.reset()
	selected_item = ""
	game_over = false
	busy = false
	started = true
	menu_layer.visible = false
	_refresh_inventory()
	await _play_outro("intro", false)
	await enter_room("dvorek")


func _on_continue() -> void:
	if GameState.load_game():
		selected_item = ""
		game_over = false
		started = true
		menu_layer.visible = false
		await enter_room(GameState.room, GameState.saved_pos, false)


func _on_quit() -> void:
	get_tree().quit()


func _on_set_voice(on: bool) -> void:
	voice_on = on
	voice_btn.text = "Hlas: ano" if voice_on else "Hlas: ne"
	if not on:
		_stop_voice()
	_save_settings()


func _on_set_music(on: bool) -> void:
	music_on = on
	if on:
		play_music(music_track if music_track != "" else "farma", true)
	else:
		music_player.stop()
	_save_settings()


func _on_set_vol(v: float) -> void:
	AudioServer.set_bus_volume_db(0, linear_to_db(maxf(v, 0.0001)))
	_save_settings()


func _on_set_full(on: bool) -> void:
	DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_FULLSCREEN if on else DisplayServer.WINDOW_MODE_WINDOWED)
	_save_settings()


func _load_settings() -> void:
	var cf := ConfigFile.new()
	if cf.load(SETTINGS_PATH) != OK:
		return
	set_voice.button_pressed = bool(cf.get_value("hra", "hlas", true))
	set_vol.value = float(cf.get_value("hra", "hlasitost", 1.0))
	set_full.button_pressed = bool(cf.get_value("hra", "cela_obrazovka", false))
	set_music.button_pressed = bool(cf.get_value("hra", "hudba", true))
	music_on = set_music.button_pressed


func _save_settings() -> void:
	var cf := ConfigFile.new()
	cf.set_value("hra", "hlas", set_voice.button_pressed)
	cf.set_value("hra", "hlasitost", set_vol.value)
	cf.set_value("hra", "hudba", set_music.button_pressed)
	cf.set_value("hra", "cela_obrazovka", set_full.button_pressed)
	cf.save(SETTINGS_PATH)


# ---------------------------------------------------------------- outro a titulky

func _on_outro_tween_done() -> void:
	_outro_done = true


func _play_outro(ending: String, full: bool = true) -> void:
	var data: Dictionary = outro_data.get(ending, {})
	outro_active = true
	_outro_skip = false
	_stop_voice()
	speech_panel.visible = false
	outro_layer = Control.new()
	outro_layer.position = Vector2.ZERO
	outro_layer.size = Vector2(W, H)
	outro_layer.mouse_filter = Control.MOUSE_FILTER_STOP
	add_child(outro_layer)
	var black := ColorRect.new()
	black.color = Color(0.03, 0.02, 0.03)
	black.size = Vector2(W, H)
	outro_layer.add_child(black)
	var head := Label.new()
	head.text = str(data.get("title", "KONEC"))
	head.position = Vector2(0, 50)
	head.size = Vector2(W, 60)
	head.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	head.add_theme_font_size_override("font_size", 44)
	head.add_theme_color_override("font_color", Color("#ffd166"))
	outro_layer.add_child(head)
	var body := RichTextLabel.new()
	body.bbcode_enabled = true
	body.fit_content = true
	body.scroll_active = false
	body.position = Vector2(120, 170)
	body.size = Vector2(720, 300)
	body.add_theme_font_size_override("normal_font_size", 24)
	body.add_theme_color_override("default_color", Color("#f5e6c4"))
	body.modulate.a = 0.0
	outro_layer.add_child(body)
	var hint := Label.new()
	hint.text = "klikni pro pokračování"
	hint.position = Vector2(0, H - 36)
	hint.size = Vector2(W, 24)
	hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	hint.add_theme_font_size_override("font_size", 14)
	hint.add_theme_color_override("font_color", Color("#8a7a5a"))
	outro_layer.add_child(hint)
	for page in data.get("pages", []):
		body.text = "[center]%s[/center]" % str(page)
		body.modulate.a = 0.0
		var tw := create_tween()
		tw.tween_property(body, "modulate:a", 1.0, 0.9)
		await outro_advance
		_outro_skip = false
	if not full:
		outro_layer.queue_free()
		outro_active = false
		return
	body.visible = false
	head.visible = false
	hint.text = "klikni pro přeskočení"
	var cr := RichTextLabel.new()
	cr.bbcode_enabled = true
	cr.fit_content = true
	cr.scroll_active = false
	cr.position = Vector2(180, H)
	cr.size = Vector2(600, 100)
	cr.add_theme_font_size_override("normal_font_size", 24)
	cr.add_theme_color_override("default_color", Color("#f5e6c4"))
	cr.text = "[center]" + "\n".join(PackedStringArray(outro_data.get("credits", ["KONEC"]))) + "[/center]"
	outro_layer.add_child(cr)
	await get_tree().process_frame
	await get_tree().process_frame
	_outro_done = false
	var h := cr.size.y
	var tw2 := create_tween()
	tw2.tween_property(cr, "position:y", -h - 40.0, 22.0 + h / 60.0)
	tw2.finished.connect(_on_outro_tween_done)
	_outro_skip = false
	while not _outro_done and not _outro_skip:
		await get_tree().process_frame
	tw2.kill()
	cr.visible = false
	hint.text = "klikni pro návrat do menu"
	var fin := Label.new()
	fin.text = "KONEC"
	fin.position = Vector2(0, 250)
	fin.size = Vector2(W, 80)
	fin.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	fin.add_theme_font_size_override("font_size", 64)
	fin.add_theme_color_override("font_color", Color("#ffd166"))
	outro_layer.add_child(fin)
	_outro_skip = false
	await outro_advance
	outro_layer.queue_free()
	outro_active = false
	started = false
	game_over = false
	_show_menu()


func _on_hint() -> void:
	if busy or outro_active:
		return
	var f := FileAccess.open("res://data/hints.json", FileAccess.READ)
	if f == null:
		return
	var arr = JSON.parse_string(f.get_as_text())
	if typeof(arr) != TYPE_ARRAY:
		return
	for h in arr:
		if GameState.check(str(h.get("if", ""))):
			await say("", str(h["text"]))
			return
