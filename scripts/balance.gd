class_name Balance
extends Resource
## All the numbers that decide how the game feels.
## Open data/balance.tres in Godot and change them in the Inspector
## (no code needed). Save, then press Play to try the new numbers.

@export_group("Pastry")
## Name shown in the game.
@export var pastry_name: String = "Croissant"
## Coins a customer pays for one pastry.
@export var pastry_price: float = 5.0
## Seconds the oven needs to bake one pastry (before upgrades).
@export var bake_seconds: float = 6.0
## How many pastries fit on the display counter.
@export var shelf_capacity: int = 6

@export_group("Customers")
## A new customer comes in this often (seconds), if there is something to buy.
@export var customer_every_seconds: float = 1.5
## How fast customers walk (pixels per second).
@export var customer_walk_speed: float = 55.0

@export_group("Upgrade: Hotter Oven")
@export var upgrade_name: String = "Hotter Oven"
## Price of the first level.
@export var upgrade_base_cost: float = 15.0
## Each level costs this much more than the last (1.15 = 15% more).
@export var upgrade_cost_growth: float = 1.15
## Each level bakes this much faster (0.2 = 20% faster).
@export var upgrade_speed_bonus: float = 0.2

@export_group("Helping out")
## Clicking the oven finishes this share of the current pastry (0.15 = 15%).
@export var help_out_fraction: float = 0.15

@export_group("Idle and saving")
## While the game is closed, the bakery keeps working for up to this many hours.
@export var offline_max_hours: float = 8.0
## Save the game this often (seconds).
@export var autosave_seconds: float = 30.0
