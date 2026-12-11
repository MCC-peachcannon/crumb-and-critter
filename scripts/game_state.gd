extends Node
## The bakery's "brain". It remembers coins, the oven upgrade level and the
## pastries on the counter, runs the oven timer, and saves/loads the game.
## It is loaded automatically (an "autoload"), so every scene can use it
## by writing GameState.something.

signal coins_changed(coins: float)
signal stock_changed(stock: int)
signal oven_level_changed(level: int)
signal pastry_baked

const SAVE_PATH := "user://save_0.json"
const SAVE_VERSION := 1

## All the tuning numbers live in data/balance.tres.
var balance: Balance = preload("res://data/balance.tres")

var coins: float = 0.0
var oven_level: int = 0
## Pastries sitting on the counter, ready to sell.
var stock: int = 0
## Seconds of baking done on the pastry currently in the oven.
var bake_progress: float = 0.0
var total_sold: int = 0

## Filled in when you come back after being away. The main scene shows it.
var welcome_back: Dictionary = {}


func _ready() -> void:
	load_game()
	var autosave := Timer.new()
	autosave.wait_time = balance.autosave_seconds
	autosave.autostart = true
	autosave.timeout.connect(save_game)
	add_child(autosave)


func _process(delta: float) -> void:
	add_bake_progress(delta)


func _notification(what: int) -> void:
	# Save when the window closes or the player switches away.
	if what == NOTIFICATION_WM_CLOSE_REQUEST or what == NOTIFICATION_APPLICATION_FOCUS_OUT:
		save_game()


# --- Oven -------------------------------------------------------------------

## Seconds to bake one pastry at the current oven level.
func bake_time() -> float:
	return balance.bake_seconds / (1.0 + balance.upgrade_speed_bonus * oven_level)


func is_shelf_full() -> bool:
	return stock >= balance.shelf_capacity


## 0.0 to 1.0: how done the pastry in the oven is.
func bake_ratio() -> float:
	return clampf(bake_progress / bake_time(), 0.0, 1.0)


func add_bake_progress(seconds: float) -> void:
	if is_shelf_full():
		return  # Nowhere to put it, so the oven waits.
	bake_progress += seconds
	while bake_progress >= bake_time() and not is_shelf_full():
		bake_progress -= bake_time()
		stock += 1
		pastry_baked.emit()
		stock_changed.emit(stock)
	if is_shelf_full():
		bake_progress = 0.0


## Clicking the oven ("Help Out") gives it a little push.
func help_out() -> void:
	add_bake_progress(bake_time() * balance.help_out_fraction)


# --- Selling ----------------------------------------------------------------

## A customer buys one pastry. Returns how many coins they paid (0 if sold out).
func sell_one() -> float:
	if stock <= 0:
		return 0.0
	stock -= 1
	total_sold += 1
	coins += balance.pastry_price
	stock_changed.emit(stock)
	coins_changed.emit(coins)
	return balance.pastry_price


# --- Upgrade ----------------------------------------------------------------

func upgrade_cost() -> float:
	return balance.upgrade_base_cost * pow(balance.upgrade_cost_growth, oven_level)


func can_afford_upgrade() -> bool:
	return coins >= upgrade_cost()


func buy_upgrade() -> bool:
	if not can_afford_upgrade():
		return false
	coins -= upgrade_cost()
	oven_level += 1
	coins_changed.emit(coins)
	oven_level_changed.emit(oven_level)
	save_game()
	return true


# --- Saving and loading -----------------------------------------------------

func save_game() -> void:
	var data := {
		"save_version": SAVE_VERSION,
		"last_saved_unix": Time.get_unix_time_from_system(),
		"coins": coins,
		"oven_level": oven_level,
		"stock": stock,
		"bake_progress": bake_progress,
		"total_sold": total_sold,
	}
	# Write to a temp file first, then swap it in, so a crash can't corrupt the save.
	var tmp_path := SAVE_PATH + ".tmp"
	var file := FileAccess.open(tmp_path, FileAccess.WRITE)
	if file == null:
		push_warning("Could not save the game: %s" % error_string(FileAccess.get_open_error()))
		return
	file.store_string(JSON.stringify(data, "\t"))
	file.close()
	DirAccess.rename_absolute(tmp_path, SAVE_PATH)


func load_game() -> void:
	if not FileAccess.file_exists(SAVE_PATH):
		return
	var text := FileAccess.get_file_as_string(SAVE_PATH)
	var data = JSON.parse_string(text)
	if typeof(data) != TYPE_DICTIONARY:
		push_warning("Save file was unreadable, starting fresh.")
		return
	coins = float(data.get("coins", 0.0))
	oven_level = int(data.get("oven_level", 0))
	stock = int(data.get("stock", 0))
	bake_progress = float(data.get("bake_progress", 0.0))
	total_sold = int(data.get("total_sold", 0))
	_apply_time_away(float(data.get("last_saved_unix", 0.0)))


## Works out what the bakery did while the game was closed, in one go.
## Sales are limited by the slower of the oven and the customers.
func _apply_time_away(last_saved_unix: float) -> void:
	if last_saved_unix <= 0.0:
		return
	var away := Time.get_unix_time_from_system() - last_saved_unix
	if away <= 0.0:
		return  # Clock went backwards: award nothing.
	var counted := minf(away, balance.offline_max_hours * 3600.0)

	var baked := int((counted + bake_progress) / bake_time())
	var customers := int(counted / balance.customer_every_seconds)
	var sold := mini(stock + baked, customers)
	var earned := sold * balance.pastry_price

	stock = mini(stock + baked - sold, balance.shelf_capacity)
	coins += earned
	total_sold += sold
	bake_progress = 0.0

	if away >= 60.0 and sold > 0:
		welcome_back = {
			"seconds_away": away,
			"sold": sold,
			"earned": earned,
			"capped": away > counted,
		}


## Starts a brand-new bakery (used by the Reset button).
func reset_game() -> void:
	coins = 0.0
	oven_level = 0
	stock = 0
	bake_progress = 0.0
	total_sold = 0
	welcome_back = {}
	save_game()
	coins_changed.emit(coins)
	stock_changed.emit(stock)
	oven_level_changed.emit(oven_level)


# --- Helpers ----------------------------------------------------------------

## Turns big numbers into short text: 1234 -> "1.2K", 3400000 -> "3.4M".
static func short_number(value: float) -> String:
	var suffixes := ["", "K", "M", "B", "T", "Qa", "Qi"]
	var i := 0
	while absf(value) >= 1000.0 and i < suffixes.size() - 1:
		value /= 1000.0
		i += 1
	if i == 0:
		return str(int(floor(value)))
	return "%.1f%s" % [value, suffixes[i]]


static func duration_text(seconds: float) -> String:
	var mins := int(seconds / 60.0)
	if mins < 60:
		return "%d min" % mins
	return "%dh %02dm" % [mins / 60, mins % 60]
