extends Node2D
## The bakery scene. It shows what GameState is doing: the oven, the baker,
## the pastries on the counter, customers, coins and the upgrade button.
## Move things around in the 2D view of scenes/main.tscn; this script
## finds them by name.

const CustomerScene := preload("res://scenes/customer.tscn")

@onready var oven: Sprite2D = $Oven
@onready var oven_bar_fill: ColorRect = $Oven/BarBack/BarFill
@onready var baker: Sprite2D = $Baker
@onready var baker_zzz: Label = $Baker/Zzz
@onready var shelf_slots: Node2D = $Counter/ShelfSlots
@onready var customers: Node2D = $Customers
@onready var effects: Node2D = $Effects
@onready var counter_spot: Marker2D = $CounterSpot
@onready var street_end: Marker2D = $StreetEnd
@onready var customer_timer: Timer = $CustomerTimer

@onready var coin_label: Label = $HUD/CoinBox/HBox/CoinLabel
@onready var upgrade_button: Button = $HUD/UpgradeButton
@onready var info_label: Label = $HUD/InfoLabel
@onready var hint_label: Label = $HUD/HintLabel
@onready var reset_button: Button = $HUD/ResetButton
@onready var welcome_panel: PanelContainer = $HUD/WelcomeBack
@onready var welcome_text: Label = $HUD/WelcomeBack/VBox/Text
@onready var collect_button: Button = $HUD/WelcomeBack/VBox/Collect

var _anim_time := 0.0
## Customers walking in who will buy a pastry when they arrive.
var _customers_on_the_way := 0
var _times_helped := 0


func _ready() -> void:
	var b := GameState.balance
	customer_timer.wait_time = b.customer_every_seconds
	customer_timer.timeout.connect(_on_customer_timer)
	customer_timer.start()

	GameState.coins_changed.connect(func(_c): _refresh_hud())
	GameState.stock_changed.connect(func(_s): _refresh_shelf())
	GameState.oven_level_changed.connect(func(_l): _refresh_hud())
	upgrade_button.pressed.connect(_on_upgrade_pressed)
	reset_button.pressed.connect(_on_reset_pressed)
	collect_button.pressed.connect(func(): welcome_panel.hide())

	_refresh_hud()
	_refresh_shelf()
	_show_welcome_back()


func _process(delta: float) -> void:
	_anim_time += delta
	var shelf_full := GameState.is_shelf_full()

	# Oven: fire flickers while baking, goes cold when the counter is full.
	oven.frame = 0 if shelf_full else 1 + int(_anim_time * 5.0) % 2
	oven_bar_fill.size.x = oven_bar_fill.get_parent().size.x * GameState.bake_ratio()

	# Baker: kneads while the oven works, naps when there is nothing to do.
	baker.frame = 3 if shelf_full else 1 + int(_anim_time * 4.0) % 2
	baker_zzz.visible = shelf_full
	if shelf_full:
		baker_zzz.position.y = -32 + sin(_anim_time * 2.0) * 2.0

	upgrade_button.disabled = not GameState.can_afford_upgrade()


func _unhandled_input(event: InputEvent) -> void:
	var clicked: bool = event is InputEventMouseButton and event.pressed \
		and event.button_index == MOUSE_BUTTON_LEFT
	if clicked and oven.get_rect().has_point(oven.to_local(event.position)):
		_help_out()


func _help_out() -> void:
	if GameState.is_shelf_full():
		_float_text("Counter full!", oven.position + Vector2(0, -60))
		return
	GameState.help_out()
	_times_helped += 1
	if _times_helped == 5:
		hint_label.text = "Spend coins on the %s!" % GameState.balance.upgrade_name
	# A little squish so the click feels good.
	var tween := create_tween()
	oven.scale = Vector2(1.08, 0.92)
	tween.tween_property(oven, "scale", Vector2.ONE, 0.15)


# --- Customers --------------------------------------------------------------

func _on_customer_timer() -> void:
	# Only send someone in if there is a pastry left for them.
	if GameState.stock - _customers_on_the_way <= 0:
		return
	_customers_on_the_way += 1
	var c: Sprite2D = CustomerScene.instantiate()
	customers.add_child(c)
	c.position.y = counter_spot.position.y
	var stop_x := counter_spot.position.x + randf_range(-12.0, 12.0)
	c.start(street_end.position.x, stop_x, GameState.balance.customer_walk_speed)
	c.reached_counter.connect(_on_customer_reached_counter)


func _on_customer_reached_counter(c: Sprite2D) -> void:
	_customers_on_the_way -= 1
	var paid := GameState.sell_one()
	if paid > 0.0:
		_float_text("+" + GameState.short_number(paid), c.position + Vector2(0, -34), Color(1.0, 0.92, 0.55))


# --- HUD --------------------------------------------------------------------

func _refresh_hud() -> void:
	var b := GameState.balance
	coin_label.text = GameState.short_number(GameState.coins)
	upgrade_button.text = "%s  Lv %d\nCost: %s coins" % [
		b.upgrade_name, GameState.oven_level, GameState.short_number(GameState.upgrade_cost())]
	info_label.text = "1 %s every %.1fs" % [b.pastry_name.to_lower(), GameState.bake_time()]


func _refresh_shelf() -> void:
	var slots := shelf_slots.get_children()
	for i in slots.size():
		slots[i].visible = i < GameState.stock


func _on_upgrade_pressed() -> void:
	if GameState.buy_upgrade():
		_float_text("Faster!", oven.position + Vector2(0, -60), Color(1.0, 0.6, 0.3))


func _on_reset_pressed() -> void:
	# Ask once before wiping the save.
	if reset_button.text != "Sure?":
		reset_button.text = "Sure?"
		get_tree().create_timer(2.5).timeout.connect(func(): reset_button.text = "Reset")
		return
	reset_button.text = "Reset"
	GameState.reset_game()
	_times_helped = 0
	hint_label.text = "Click the oven to help bake!"


func _show_welcome_back() -> void:
	var w := GameState.welcome_back
	if w.is_empty():
		welcome_panel.hide()
		return
	var text := "You were away %s.\nYour crew sold %s %ss\nand earned %s coins!" % [
		GameState.duration_text(w.seconds_away), GameState.short_number(w.sold),
		GameState.balance.pastry_name.to_lower(), GameState.short_number(w.earned)]
	if w.capped:
		text += "\n(The bakery works up to %d hours\nwhile you're away.)" % int(GameState.balance.offline_max_hours)
	welcome_text.text = text
	welcome_panel.show()
	GameState.welcome_back = {}


# --- Effects ----------------------------------------------------------------

## Text that floats up and fades, like "+5".
func _float_text(text: String, at: Vector2, color := Color.WHITE) -> void:
	var label := Label.new()
	label.text = text
	label.add_theme_color_override("font_color", color)
	label.add_theme_color_override("font_outline_color", Color(0.227, 0.141, 0.125))
	label.add_theme_constant_override("outline_size", 4)
	label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	label.size = Vector2(80, 12)
	label.position = at - Vector2(40, 6)
	effects.add_child(label)
	var tween := create_tween().set_parallel()
	tween.tween_property(label, "position:y", label.position.y - 16, 0.8)
	tween.tween_property(label, "modulate:a", 0.0, 0.8).set_delay(0.3)
	tween.chain().tween_callback(label.queue_free)
