# Crumb & Critter

A cozy pixel-art idle bakery run by animals, made with [Godot 4.8](https://godotengine.org/download).

This is the **first playable prototype**: one oven, one pastry (the croissant), coins, and one upgrade, in an isometric pixel-art view with the shop on the left and the kitchen on the right.

## How to play

- The bear bakes croissants in the oven. Finished croissants ride the conveyor belt to the counter.
- Mouse customers walk in, buy a croissant for 5 coins, and leave.
- **Click the oven** to help it bake faster.
- Spend coins on **Hotter Oven** to bake faster for good.
- If the counter is full, the oven stops and the bear naps. That means customers are the slow part.
- The taped spots marked "Mixing" and "Decor" are where the next stations of the production line will go.
- Close the game and come back later: the bakery keeps working for up to 8 hours and shows you what it earned.

## Open the project in Godot

1. Download **Godot 4.8** (the standard version, not .NET) from https://godotengine.org/download and unzip it. There is nothing to install.
2. Download this project: on GitHub, click the green **Code** button, then **Download ZIP**, and unzip it.
3. Open Godot, click **Import**, pick the `project.godot` file in the unzipped folder, then **Import & Edit**.
4. Press **F5** (or the ▶ button at the top right) to play.

## Where things are

| Folder / file | What it is |
|---|---|
| `art/` | All the pictures. Swap these for your own; see `art/README.md`. |
| `data/balance.tres` | All the game numbers (prices, bake time, upgrade cost). Double-click it in Godot and edit them in the Inspector on the right. |
| `scenes/main.tscn` | The bakery screen. Open it and drag things around in the 2D view to move them. |
| `scenes/customer.tscn` | The customer. |
| `scripts/` | The code. You shouldn't need to touch it. |
| `fonts/` | The pixel font ([Silkscreen](https://fonts.google.com/specimen/Silkscreen), free under the SIL Open Font License). |
| `tools/` | Helpers for making builds and placeholder art. Not part of the game. |

## Making a build (a game file you can share)

In Godot: **Project → Export…**, pick **Windows**, **Mac** or **Web**, then **Export Project**. The first time, Godot will ask you to download "export templates": click the link it shows and let it download.

The Mac build is not signed by Apple, so the first time you open it, right-click the app and choose **Open**, then **Open** again.
