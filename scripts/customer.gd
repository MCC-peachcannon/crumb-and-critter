extends Sprite2D
## A customer: walks in from the door to the counter, buys a pastry, walks out.

signal reached_counter(customer: Sprite2D)

var walk_speed := 55.0
var _counter_x := 0.0
var _exit_x := 0.0
var _state := "walking_in"
var _anim_time := 0.0


func start(from_x: float, counter_x: float, speed: float) -> void:
	position.x = from_x
	_counter_x = counter_x
	_exit_x = from_x + 20.0
	walk_speed = speed


func _process(delta: float) -> void:
	match _state:
		"walking_in":
			_walk_towards(_counter_x, delta)
			if is_equal_approx(position.x, _counter_x):
				_state = "buying"
				frame = 0
				reached_counter.emit(self)
				await get_tree().create_timer(0.6).timeout
				_state = "walking_out"
		"walking_out":
			_walk_towards(_exit_x, delta)
			if is_equal_approx(position.x, _exit_x):
				queue_free()


func _walk_towards(target_x: float, delta: float) -> void:
	flip_h = target_x > position.x  # The art faces left; flip when walking right.
	position.x = move_toward(position.x, target_x, walk_speed * delta)
	_anim_time += delta
	frame = int(_anim_time * 6.0) % hframes
