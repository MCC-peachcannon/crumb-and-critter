extends Node
## Test helper (not part of the game): plays the bakery for a few seconds
## and saves screenshots. Run: godot res://tools/screenshot_runner.tscn

func _ready() -> void:
	GameState.reset_game()
	var main = load("res://scenes/main.tscn").instantiate()
	add_child(main)
	await get_tree().create_timer(0.5).timeout
	for i in 8:
		var ev := InputEventMouseButton.new()
		ev.button_index = MOUSE_BUTTON_LEFT
		ev.pressed = true
		ev.position = Vector2(340, 160)
		main._unhandled_input(ev)
		await get_tree().create_timer(0.15).timeout
	await get_tree().create_timer(9.0).timeout
	await _shot("1_playing")
	GameState.coins += 100
	GameState.coins_changed.emit(GameState.coins)
	main.upgrade_button.pressed.emit()
	await get_tree().create_timer(0.3).timeout
	await _shot("2_upgraded")
	print("coins=", GameState.coins, " level=", GameState.oven_level, " stock=", GameState.stock, " sold=", GameState.total_sold)
	GameState.welcome_back = {"seconds_away": 3 * 3600 + 720.0, "sold": 2400, "earned": 12000.0, "capped": false}
	main._show_welcome_back()
	await get_tree().create_timer(0.2).timeout
	await _shot("3_welcome")
	get_tree().quit()

func _shot(name: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("/root/shots/%s.png" % name)
