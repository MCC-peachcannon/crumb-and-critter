extends Sprite2D
## A customer: walks in through the door, along the floor lines to the
## counter, buys a pastry, then walks back out the same way.

signal reached_counter(customer: Sprite2D)

var walk_speed := 40.0
var _path: Array[Vector2] = []
var _next := 0
var _state := "walking_in"
var _anim_time := 0.0


## path: the spots to walk through, from the door to the counter.
func start(path: Array[Vector2], speed: float) -> void:
	_path = path
	position = path[0]
	_next = 1
	walk_speed = speed
	modulate.a = 0.0
	create_tween().tween_property(self, "modulate:a", 1.0, 0.3)


func _process(delta: float) -> void:
	if _state == "buying" or _state == "leaving":
		return
	var target := _path[_next]
	_walk_towards(target, delta)
	if position.is_equal_approx(target):
		if _state == "walking_in":
			if _next < _path.size() - 1:
				_next += 1
			else:
				_buy()
		elif _next > 0:
			_next -= 1
		else:
			_state = "leaving"
			var t := create_tween()
			t.tween_property(self, "modulate:a", 0.0, 0.3)
			t.tween_callback(queue_free)


func _buy() -> void:
	_state = "buying"
	frame = 0
	reached_counter.emit(self)
	await get_tree().create_timer(0.6).timeout
	_state = "walking_out"
	_next = _path.size() - 2


func _walk_towards(target: Vector2, delta: float) -> void:
	if target.x != position.x:
		flip_h = target.x > position.x  # The art faces left; flip when walking right.
	position = position.move_toward(target, walk_speed * delta)
	_anim_time += delta
	frame = int(_anim_time * 6.0) % hframes
