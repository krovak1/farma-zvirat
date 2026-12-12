extends Control
## Minihra „Zastav traktor“ (střílečka ve stylu Moorhuhn) a dvě animované scény finále.
## mode: "game" = minihra, "chycen" = traktor zastaví v řepce, "utek" = prasata ujedou.
## Ovládání minihry: levé tlačítko = výstřel, pravé tlačítko / R = nabíjení, Esc = vzdát se.

signal finished(win: bool)

const W := 960.0
const H := 600.0
const STAGE_H := 470.0
const GROUND := 440.0
const MAG := 8
const RELOAD_TIME := 0.9
const TRACTOR_HP := 12
const TIME_LIMIT := 60.0

var main: Node
var mode := "game"
var win := false
var score := 0
var ammo := MAG
var reload_left := 0.0
var time_left := TIME_LIMIT
var hp := TRACTOR_HP
var state := "ready"      # ready -> play -> end
var state_t := 0.0
var t := 0.0
var crows: Array = []
var parts: Array = []
var spawn_cd := 0.5
var recoil := 0.0
var shake := 0.0
var shot_flash := 0.0
var rig_x := -420.0
var rig_dir := 1.0
var rig_speed := 140.0
var rig_pass := 0
var rig_active := false
var wheel := 0.0
var puff_cd := 0.0
var result_text := ""
var _prev_mouse := Input.MOUSE_MODE_VISIBLE
var _done := false
var _cut_text := ""


func _ready() -> void:
	size = Vector2(W, H)
	mouse_filter = Control.MOUSE_FILTER_STOP
	if mode == "game":
		_prev_mouse = Input.mouse_mode
		Input.mouse_mode = Input.MOUSE_MODE_HIDDEN
	else:
		rig_x = W + 420.0 if mode == "chycen" else 40.0
		rig_dir = -1.0 if mode == "chycen" else 1.0
		rig_speed = 260.0
		rig_active = true
		state = "play"


func _exit_tree() -> void:
	if mode == "game":
		Input.mouse_mode = _prev_mouse


# ---------------------------------------------------------------- vstup

func _input(event: InputEvent) -> void:
	if _done:
		return
	var handled := false
	if mode != "game":
		if (event is InputEventMouseButton and event.pressed) \
				or (event is InputEventKey and event.pressed and not event.echo):
			state_t = 99.0   # přeskočit scénu
			handled = true
	else:
		if event is InputEventKey and event.pressed and not event.echo:
			handled = true
			if event.keycode == KEY_R:
				_reload()
			elif event.keycode == KEY_ESCAPE and state == "play":
				_end(false, "Vzdal ses.")
		elif event is InputEventMouseButton and event.pressed:
			handled = true
			if state == "play":
				if event.button_index == MOUSE_BUTTON_LEFT:
					if Rect2(W - 180, 484, 160, 56).has_point(event.position):
						_reload()
					elif event.position.y < STAGE_H:
						_shoot(event.position)
					elif ammo == 0:
						_reload()
				elif event.button_index == MOUSE_BUTTON_RIGHT:
					_reload()
	if handled:
		get_viewport().set_input_as_handled()


func _reload() -> void:
	if reload_left > 0.0 or ammo == MAG or state != "play":
		return
	reload_left = RELOAD_TIME
	main.play_sfx("reload")


func _shoot(p: Vector2) -> void:
	if reload_left > 0.0:
		return
	if ammo <= 0:
		main.play_sfx("empty")
		_reload()
		return
	ammo -= 1
	recoil = 1.0
	shot_flash = 0.08
	main.play_sfx("shot")
	# vrány (nejbližší, tedy největší, mají přednost)
	var best := -1
	for i in crows.size():
		var c: Dictionary = crows[i]
		if c["dead"]:
			continue
		var r: float = 30.0 * float(c["s"])
		if p.distance_to(c["p"] + Vector2(0, -26.0 * float(c["s"]))) < r and (best < 0 or c["s"] > crows[best]["s"]):
			best = i
	if best >= 0:
		var c: Dictionary = crows[best]
		c["dead"] = true
		c["v"] = Vector2(c["v"].x * 0.3, -60.0)
		score += int(c["pts"])
		main.play_sfx("crow")
		_burst(p, 10, Color(0.1, 0.1, 0.12), "feather")
		_float_text(p, "+%d" % int(c["pts"]), Color("#ffd166"))
	elif rig_active and _rig_rect().has_point(p) and hp > 0:
		hp -= 1
		score += 50
		shake = 0.25
		main.play_sfx("metal")
		_burst(p, 8, Color(0.75, 0.8, 0.85), "spark")
		_burst(p, 6, Color(0.35, 0.75, 0.4), "money")
		_float_text(p, "-1", Color("#ff8a65"))
		if hp <= 0:
			_end(true, "Traktor stojí!")
	if ammo == 0:
		_reload()


func _end(w: bool, text: String) -> void:
	if state == "end":
		return
	win = w
	result_text = text
	state = "end"
	state_t = 0.0
	main.play_sfx("win" if w else "lose")
	if w:
		rig_speed = 0.0
		_burst(_rig_rect().get_center(), 24, Color(0.35, 0.75, 0.4), "money")


# ---------------------------------------------------------------- logika

func _rig_rect() -> Rect2:
	# obdélník nákladu a traktoru v souřadnicích scény
	if rig_dir > 0.0:
		return Rect2(rig_x - 300.0, GROUND - 150.0, 350.0, 150.0)
	return Rect2(rig_x - 50.0, GROUND - 150.0, 350.0, 150.0)


func _burst(p: Vector2, n: int, col: Color, kind: String) -> void:
	for i in n:
		var a := randf() * TAU
		var sp := randf_range(40.0, 260.0)
		parts.append({"p": p, "v": Vector2(cos(a), sin(a) - 0.6) * sp, "life": randf_range(0.5, 1.2), "col": col,
				"kind": kind, "rot": randf() * TAU, "text": ""})


func _float_text(p: Vector2, s: String, col: Color) -> void:
	parts.append({"p": p, "v": Vector2(0, -50), "life": 0.9, "col": col, "kind": "text", "rot": 0.0, "text": s})


func _spawn_crow() -> void:
	var near := randi() % 3
	var s: float = [0.55, 0.85, 1.25][near]
	var pts: int = [40, 25, 15][near]
	var from_left := randf() < 0.5
	var y := randf_range(60.0, 250.0)
	var sp := randf_range(110.0, 200.0) / (s * 0.7 + 0.3)
	crows.append({"p": Vector2(-60.0 if from_left else W + 60.0, y), "v": Vector2(sp if from_left else -sp, 0.0),
			"s": s, "pts": pts, "dead": false, "ph": randf() * 6.0, "base": y})


func _process(delta: float) -> void:
	if _done:
		return
	t += delta
	state_t += delta
	wheel += delta * (rig_speed * 0.03 if rig_active else 0.0)
	recoil = maxf(0.0, recoil - delta * 6.0)
	shake = maxf(0.0, shake - delta)
	shot_flash = maxf(0.0, shot_flash - delta)
	if mode == "game":
		_process_game(delta)
	else:
		_process_cut(delta)
	_update_parts(delta)
	queue_redraw()


func _update_parts(delta: float) -> void:
	for pr in parts:
		pr["life"] -= delta
		if pr["kind"] in ["feather", "money", "spark"]:
			pr["v"].y += 380.0 * delta
		pr["p"] += pr["v"] * delta
		pr["rot"] += delta * 6.0
	parts = parts.filter(func(x): return x["life"] > 0.0)


func _process_game(delta: float) -> void:
	if state == "ready":
		if state_t > 2.4:
			state = "play"
			state_t = 0.0
		return
	if state == "end":
		_move_rig(delta)
		_move_crows(delta)
		if state_t > 2.8:
			_finish()
		return
	if reload_left > 0.0:
		reload_left -= delta
		if reload_left <= 0.0:
			ammo = MAG
	time_left -= delta
	if time_left <= 0.0:
		_end(false, "Traktor ujel.")
		return
	if not rig_active and TIME_LIMIT - time_left > 4.0:
		rig_active = true
		rig_x = -420.0
		rig_dir = 1.0
		main.play_sfx("tractor")
	spawn_cd -= delta
	if spawn_cd <= 0.0:
		spawn_cd = randf_range(0.7, 1.4)
		_spawn_crow()
	_move_rig(delta)
	_move_crows(delta)


func _move_rig(delta: float) -> void:
	if not rig_active:
		return
	rig_x += rig_dir * rig_speed * delta
	puff_cd -= delta
	if puff_cd <= 0.0 and rig_speed > 0.0:
		puff_cd = 0.12
		var r := _rig_rect()
		var ex: float = r.position.x + (310.0 if rig_dir > 0.0 else 40.0)
		parts.append({"p": Vector2(ex, GROUND - 160.0), "v": Vector2(-rig_dir * 30.0, -50.0), "life": 1.1,
				"col": Color(0.25, 0.25, 0.28, 0.7), "kind": "smoke", "rot": 0.0, "text": ""})
	if mode == "game" and state == "play":
		if rig_dir > 0.0 and rig_x > W + 420.0:
			rig_dir = -1.0
			rig_pass += 1
			rig_speed = 150.0 + 45.0 * rig_pass
			main.play_sfx("tractor")
		elif rig_dir < 0.0 and rig_x < -420.0:
			rig_dir = 1.0
			rig_pass += 1
			rig_speed = 150.0 + 45.0 * rig_pass
			main.play_sfx("tractor")


func _move_crows(delta: float) -> void:
	for c in crows:
		c["ph"] += delta
		if c["dead"]:
			c["v"].y += 520.0 * delta
		else:
			c["p"].y = c["base"] + sin(c["ph"] * 2.5) * 14.0
		c["p"] += c["v"] * delta
	crows = crows.filter(func(c): return c["p"].x > -120.0 and c["p"].x < W + 120.0 and c["p"].y < H)


func _process_cut(delta: float) -> void:
	# scény finále: krátká jízda a závěrečný titulek
	if mode == "chycen":
		if rig_x > 560.0:
			rig_x -= rig_speed * delta * clampf((rig_x - 560.0) / 160.0, 0.12, 1.0)
		else:
			rig_speed = 0.0
			if _cut_text == "":
				_cut_text = "Traktor zakašlal, zaškytal a zastavil v řepce."
				main.play_sfx("metal")
				_burst(Vector2(rig_x, GROUND - 100.0), 16, Color(0.8, 0.8, 0.8, 0.8), "smoke")
	else:
		rig_x += rig_speed * delta
		if rig_x > W + 400.0 and _cut_text == "":
			_cut_text = "Prase se nevzdá. Prase uteče."
		if state_t > 1.0 and int(state_t * 4.0) % 2 == 0 and puff_cd <= 0.0:
			puff_cd = 0.2
		puff_cd -= delta
		if puff_cd <= 0.0:
			puff_cd = 0.1
			parts.append({"p": Vector2(rig_x - 320.0, GROUND - 10.0), "v": Vector2(-60.0, -30.0), "life": 1.2,
					"col": Color(0.7, 0.6, 0.45, 0.6), "kind": "smoke", "rot": 0.0, "text": ""})
	if state_t > 9.0 or (_cut_text != "" and state_t > 6.0 and mode == "utek"):
		_finish()
	elif mode == "chycen" and _cut_text != "" and state_t > 7.5:
		_finish()


func _finish() -> void:
	if _done:
		return
	_done = true
	finished.emit(win)
	queue_free()


# ---------------------------------------------------------------- kreslení

func _draw() -> void:
	var off := Vector2.ZERO
	if shake > 0.0:
		off = Vector2(randf_range(-4, 4), randf_range(-3, 3)) * shake * 4.0
	draw_set_transform(off, 0.0, Vector2.ONE)
	_draw_bg()
	for c in crows:
		_draw_crow(c)
	if rig_active:
		_draw_rig()
	_draw_parts()
	draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
	if mode == "game":
		_draw_hud()
		_draw_overlay()
		_draw_cross()
	else:
		_draw_cut_overlay()


func _draw_bg() -> void:
	var tex: Texture2D = main.get_tex("rozcesti_bg")
	if tex != null:
		draw_texture_rect(tex, Rect2(0, 0, W, STAGE_H), false)
	else:
		draw_rect(Rect2(0, 0, W, STAGE_H), Color("#7fb5d6"))
		draw_rect(Rect2(0, GROUND - 20, W, STAGE_H), Color("#5c8a3c"))
	if mode == "game" or mode == "utek":
		pass
	draw_rect(Rect2(0, STAGE_H, W, H - STAGE_H), Color("#2b2019"))
	draw_rect(Rect2(0, STAGE_H, W, 3), Color("#d9a441"))


func _draw_crow(c: Dictionary) -> void:
	var tex: Texture2D = main.get_tex("vrana_%d" % (int(c["ph"] * 8.0) % 2))
	if tex == null:
		return
	var s: float = c["s"]
	var sz := Vector2(50.0, 56.0) * s
	var dirx := 1.0 if c["v"].x > 0.0 else -1.0
	var rot := 0.0
	if c["dead"]:
		rot = c["ph"] * 9.0
	draw_set_transform(c["p"] + Vector2(0, -sz.y * 0.5), rot, Vector2(dirx, 1.0))
	draw_texture_rect(tex, Rect2(-sz.x * 0.5, -sz.y * 0.5, sz.x, sz.y), false)
	draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)


func _wheel(p: Vector2, r: float, a: float) -> void:
	draw_circle(p, r, Color("#1b1b1e"))
	draw_circle(p, r * 0.62, Color("#7a1f18") if r > 30.0 else Color("#8a8a90"))
	for k in 6:
		var an := a + k * TAU / 6.0
		draw_line(p, p + Vector2(cos(an), sin(an)) * r * 0.9, Color("#d8c9a0"), 2.0)
	draw_circle(p, r * 0.18, Color("#3a3a3e"))


func _draw_rig() -> void:
	# v lokálních souřadnicích míří doprava, počátek je mezi koly na zemi
	var base := Vector2(rig_x, GROUND)
	draw_set_transform(base + Vector2(0, shake * 3.0 * sin(t * 60.0)), 0.0, Vector2(rig_dir, 1.0))
	# stín
	draw_rect(Rect2(-300, -4, 340, 6), Color(0, 0, 0, 0.25))
	# vlečka
	draw_rect(Rect2(-300, -72, 170, 46), Color("#6b4423"))
	draw_rect(Rect2(-300, -72, 170, 8), Color("#8a5a30"))
	# bedny HOTEL
	for i in 3:
		var bx := -292.0 + i * 52.0
		draw_rect(Rect2(bx, -112, 48, 40), Color("#b98a4e"))
		draw_rect(Rect2(bx, -112, 48, 40), Color("#5a3a1a"), false, 2.0)
		draw_line(Vector2(bx, -112), Vector2(bx + 48, -72), Color("#5a3a1a"), 2.0)
	# prasata
	var tb: Texture2D = main.get_tex("bonifac_0")
	var ts: Texture2D = main.get_tex("septal_0")
	var bob := sin(t * 14.0) * 1.5
	if tb != null:
		draw_texture_rect(tb, Rect2(-250, -112 - 88 + bob, 68, 88), false)
	if ts != null:
		draw_texture_rect(ts, Rect2(-290, -112 - 80 - bob, 56, 76), false)
	# peníze v bedně
	for i in 3:
		draw_rect(Rect2(-190 + i * 14, -116, 11, 6), Color("#5fae5f"))
	# traktor
	draw_rect(Rect2(-125, -70, 100, 32), Color("#c0301f"))
	draw_rect(Rect2(-35, -80, 80, 40), Color("#d23a26"))
	draw_rect(Rect2(-35, -80, 80, 8), Color("#e86a4a"))
	draw_rect(Rect2(-112, -146, 58, 72), Color("#a52a1a"))
	draw_rect(Rect2(-104, -138, 42, 34), Color("#9fd4e8"))
	draw_rect(Rect2(-116, -152, 66, 8), Color("#7a1f18"))
	draw_rect(Rect2(28, -108, 7, 30), Color("#333338"))
	_wheel(Vector2(-80, -38), 38.0, wheel)
	_wheel(Vector2(22, -24), 24.0, wheel * 1.6)
	_wheel(Vector2(-270, -22), 20.0, wheel * 1.4)
	_wheel(Vector2(-160, -22), 20.0, wheel * 1.4)
	# spojka
	draw_line(Vector2(-130, -40), Vector2(-120, -40), Color("#333338"), 4.0)
	draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
	# ukazatel zásahů nad traktorem ve hře
	if mode == "game" and state != "ready" and hp > 0:
		var r := _rig_rect()
		var w := 160.0
		var bp := Vector2(r.get_center().x - w * 0.5, r.position.y - 20.0)
		draw_rect(Rect2(bp, Vector2(w, 8)), Color(0, 0, 0, 0.6))
		draw_rect(Rect2(bp, Vector2(w * float(hp) / TRACTOR_HP, 8)), Color("#ef5350"))


func _draw_parts() -> void:
	var f := ThemeDB.fallback_font
	for pr in parts:
		var a: float = clampf(pr["life"] * 1.5, 0.0, 1.0)
		var col: Color = pr["col"]
		col.a *= a
		match pr["kind"]:
			"smoke":
				var rr: float = 6.0 + (1.1 - float(pr["life"])) * 16.0
				draw_circle(pr["p"], rr, col)
			"text":
				draw_string(f, pr["p"], pr["text"], HORIZONTAL_ALIGNMENT_CENTER, -1, 22, col)
			"money":
				draw_set_transform(pr["p"], pr["rot"], Vector2.ONE)
				draw_rect(Rect2(-6, -3, 12, 6), col)
				draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
			_:
				draw_circle(pr["p"], 2.5, col)


func _draw_hud() -> void:
	var f := ThemeDB.fallback_font
	var y := STAGE_H + 30.0
	draw_string(f, Vector2(24, y), "Skóre: %d" % score, HORIZONTAL_ALIGNMENT_LEFT, -1, 26, Color("#ffd166"))
	draw_string(f, Vector2(24, y + 38), "Čas: %d s" % int(ceil(maxf(time_left, 0.0))), HORIZONTAL_ALIGNMENT_LEFT, -1, 22, Color("#f5e6c4"))
	draw_string(f, Vector2(250, y), "Kuličky:", HORIZONTAL_ALIGNMENT_LEFT, -1, 22, Color("#f5e6c4"))
	for i in MAG:
		var full := i < ammo and reload_left <= 0.0
		draw_circle(Vector2(360 + i * 24, y - 8), 8.0, Color("#c9d1de") if full else Color("#4a4a50"))
	if reload_left > 0.0:
		draw_rect(Rect2(250, y + 16, 200, 8), Color(0, 0, 0, 0.5))
		draw_rect(Rect2(250, y + 16, 200 * (1.0 - reload_left / RELOAD_TIME), 8), Color("#ffd166"))
	draw_string(f, Vector2(250, y + 52), "Traktor:", HORIZONTAL_ALIGNMENT_LEFT, -1, 22, Color("#f5e6c4"))
	draw_rect(Rect2(350, y + 34, 200, 18), Color(0, 0, 0, 0.5))
	draw_rect(Rect2(350, y + 34, 200.0 * float(hp) / TRACTOR_HP, 18), Color("#ef5350"))
	draw_rect(Rect2(W - 180, 484, 160, 56), Color("#4a3626"))
	draw_rect(Rect2(W - 180, 484, 160, 56), Color("#d9a441"), false, 2.0)
	draw_string(f, Vector2(W - 180, 520), "Nabít (R)", HORIZONTAL_ALIGNMENT_CENTER, 160, 24, Color("#f5e6c4"))
	draw_string(f, Vector2(24, H - 12), "Levé tlačítko = střelba, pravé nebo R = nabíjení, Esc = vzdát se", HORIZONTAL_ALIGNMENT_LEFT, -1, 14, Color("#8a7a5a"))


func _draw_overlay() -> void:
	var f := ThemeDB.fallback_font
	if state == "ready":
		draw_rect(Rect2(0, 120, W, 190), Color(0, 0, 0, 0.55))
		draw_string(f, Vector2(0, 190), "ZASTAV TRAKTOR!", HORIZONTAL_ALIGNMENT_CENTER, W, 54, Color("#ffd166"))
		draw_string(f, Vector2(0, 232), "Bonifác s Šeptalem ujíždějí s penězi. Ludvova vzduchovka a osm kuliček.", HORIZONTAL_ALIGNMENT_CENTER, W, 20, Color("#f5e6c4"))
		draw_string(f, Vector2(0, 262), "Vrány dávají body. Traktor ale musíš trefit %dkrát." % TRACTOR_HP, HORIZONTAL_ALIGNMENT_CENTER, W, 20, Color("#f5e6c4"))
		draw_string(f, Vector2(0, 292), "%d" % int(ceil(2.4 - state_t)), HORIZONTAL_ALIGNMENT_CENTER, W, 22, Color("#ef5350"))
	elif state == "end":
		draw_rect(Rect2(0, 150, W, 140), Color(0, 0, 0, 0.6))
		draw_string(f, Vector2(0, 220), result_text, HORIZONTAL_ALIGNMENT_CENTER, W, 52, Color("#ffd166") if win else Color("#ef9a9a"))
		draw_string(f, Vector2(0, 262), "Skóre: %d" % score, HORIZONTAL_ALIGNMENT_CENTER, W, 24, Color("#f5e6c4"))


func _draw_cross() -> void:
	var m := get_local_mouse_position()
	var col := Color("#ff4d3a") if reload_left <= 0.0 else Color("#888888")
	var s := 1.0 + recoil * 0.4
	draw_arc(m, 16.0 * s, 0.0, TAU, 28, col, 2.0)
	draw_line(m + Vector2(-26, 0) * s, m + Vector2(-8, 0) * s, col, 2.0)
	draw_line(m + Vector2(26, 0) * s, m + Vector2(8, 0) * s, col, 2.0)
	draw_line(m + Vector2(0, -26) * s, m + Vector2(0, -8) * s, col, 2.0)
	draw_line(m + Vector2(0, 26) * s, m + Vector2(0, 8) * s, col, 2.0)
	draw_circle(m, 2.0, col)
	if shot_flash > 0.0:
		draw_circle(m, 22.0, Color(1, 0.9, 0.5, 0.5))


func _draw_cut_overlay() -> void:
	var f := ThemeDB.fallback_font
	var a := clampf(state_t / 0.6, 0.0, 1.0)
	draw_rect(Rect2(0, 0, W, 30), Color(0, 0, 0, 0.35))
	if _cut_text != "":
		draw_rect(Rect2(0, 480, W, 70), Color(0, 0, 0, 0.75))
		draw_string(f, Vector2(0, 524), _cut_text, HORIZONTAL_ALIGNMENT_CENTER, W, 28, Color("#ffd166"))
	if mode == "utek" and rig_x > W + 100.0:
		draw_rect(Rect2(0, 0, W, H), Color(0, 0, 0, clampf((rig_x - W - 100.0) / 300.0, 0.0, 0.85)))
	draw_rect(Rect2(0, 0, W, H), Color(0, 0, 0, 1.0 - a))
	draw_string(f, Vector2(0, H - 14), "klikni pro přeskočení", HORIZONTAL_ALIGNMENT_CENTER, W, 14, Color("#8a7a5a"))
