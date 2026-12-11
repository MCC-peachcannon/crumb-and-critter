extends Node2D
## The bakery scene. It shows what GameState is doing: the oven, the baker,
## pastries riding the belt to the counter, customers, coins and the upgrade.
## Move things around in the 2D view of scenes/main.tscn; this script
## finds them by name. The little "+" markers (Door, Turn, CounterSpot,
## BeltStart, BeltEnd) are the paths customers and pastries follow.

const CustomerScene := preload("res://scenes/customer.tscn")
const PastryTexture := preload("res://art/croissant.png")
## How fast pastries ride the conveyor belt (pixels per second).
const BELT_SPEED := 30.0

@onready var oven: Sprite2D = $World/Oven
@onready var oven_bar_fill: ColorRect = $World/Oven/BarBack/BarFill
@onready var baker: Sprite2D = $World/Baker
@onready var baker_zzz: Label = $World/Baker/Zzz
@onready var shelf_slots: Node2D = $World/Counter/ShelfSlots
@onready var customers: Node2D = $World/Customers
@onready var belt_items: Node2D = $BeltItems
@onready var effects: Node2D = $Effects
@onready var door: Marker2D = $Paths/Door
@onready var turn: Marker2D = $Paths/Turn
@onready var counter_spot: Marker2D = $Paths/CounterSpot
@onready var belt_start: Marker2D = $Paths/BeltStart
@onready var belt_end: Marker2D = $Paths/BeltEnd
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
## Pastries riding the belt (already baked, not on the counter yet).
var _on_belt := 0
var _times_helped := 0


func _ready() -> void:
	var b := GameState.balance
	customer_timer.wait_time = b.customer_every_seconds
	customer_timer.timeout.connect(_on_customer_timer)
	customer_timer.start()

	GameState.coins_changed.connect(func(_c): _refresh_hud())
	GameState.stock_changed.connect(func(_s): _refresh_shelf())
	GameState.pastry_baked.connect(_send_pastry_down_belt)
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
		_float_text("Counter full!", oven.position + Vector2(24, -56))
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
	# Only send someone in if there is a pastry on the counter for them.
	if _on_counter() - _customers_on_the_way <= 0:
		return
	_customers_on_the_way += 1
	var c: Sprite2D = CustomerScene.instantiate()
	customers.add_child(c)
	# Stand at a slightly different spot along the counter each time.
	var wiggle := Vector2(16, -8) * randf_range(-1.0, 1.0)
	var path: Array[Vector2] = [door.position, turn.position, counter_spot.position + wiggle]
	c.start(path, GameState.balance.customer_walk_speed)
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


## Pastries actually sitting on the counter (not still on the belt).
func _on_counter() -> int:
	return maxi(GameState.stock - _on_belt, 0)


func _refresh_shelf() -> void:
	var slots := shelf_slots.get_children()
	for i in slots.size():
		slots[i].visible = i < _on_counter()


func _send_pastry_down_belt() -> void:
	_on_belt += 1
	_refresh_shelf()
	var p := Sprite2D.new()
	p.texture = PastryTexture
	p.offset = Vector2(0, -6)
	p.position = belt_start.position
	belt_items.add_child(p)
	var seconds := belt_start.position.distance_to(belt_end.position) / BELT_SPEED
	var t := create_tween()
	t.tween_property(p, "position", belt_end.position, seconds)
	t.tween_callback(_pastry_reached_counter.bind(p))


func _pastry_reached_counter(p: Sprite2D) -> void:
	p.queue_free()
	_on_belt = maxi(_on_belt - 1, 0)
	_refresh_shelf()


func _on_upgrade_pressed() -> void:
	if GameState.buy_upgrade():
		_float_text("Faster!", oven.position + Vector2(24, -56), Color(1.0, 0.6, 0.3))


func _on_reset_pressed() -> void:
	# Ask once before wiping the save.
	if reset_button.text != "Sure?":
		reset_button.text = "Sure?"
		get_tree().create_timer(2.5).timeout.connect(func(): reset_button.text = "Reset")
		return
	reset_button.text = "Reset"
	for p in belt_items.get_children():
		p.queue_free()
	_on_belt = 0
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
