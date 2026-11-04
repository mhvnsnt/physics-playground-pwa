## Light phone-prototype character controller (Godot 4, CharacterBody3D).
## Lyra-pattern movement, re-implemented in GDScript: walk/run, jump,
## gravity, camera-relative input. No Lyra code, no model asset — the
## node is a placeholder capsule until a real GLB is imported and
## retargeted through PhysiqueBoneMap.
extends CharacterBody3D

@export var walk_speed: float = 4.0
@export var run_speed: float = 7.0
@export var jump_velocity: float = 5.0
@export var gravity: float = 9.8

## Jiggle chains, same categories as the PWA jiggle lab.
## Each chain is a simple spring-damper offset on a bone; the PWA
## Verlet rope (stiffness 60, damping 1.4) is the reference solver —
## this GDScript spring is a prototype approximation, NOT a solver match.
@export var jiggle_stiffness: float = 60.0
@export var jiggle_damping: float = 1.4
var _jiggle_offset: Vector3 = Vector3.ZERO
var _jiggle_velocity: Vector3 = Vector3.ZERO

func _physics_process(delta: float) -> void:
	if not is_on_floor():
		velocity.y -= gravity * delta
	var input_dir: Vector2 = Input.get_vector("move_left", "move_right", "move_forward", "move_back")
	var speed: float = run_speed if Input.is_action_pressed("run") else walk_speed
	var direction: Vector3 = (transform.basis * Vector3(input_dir.x, 0, input_dir.y)).normalized()
	velocity.x = direction.x * speed
	velocity.z = direction.z * speed
	if Input.is_action_just_pressed("jump") and is_on_floor():
		velocity.y = jump_velocity
	move_and_slide()

## poke(chain_strength): impulse response — the "real physics reaction"
## in miniature. Returns the offset so a test can assert it decays.
func poke(impulse: Vector3, delta: float) -> Vector3:
	_jiggle_velocity += impulse
	var accel: Vector3 = -jiggle_stiffness * _jiggle_offset - jiggle_damping * _jiggle_velocity
	_jiggle_velocity += accel * delta
	_jiggle_offset += _jiggle_velocity * delta
	return _jiggle_offset
