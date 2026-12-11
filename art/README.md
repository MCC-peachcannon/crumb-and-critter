# Art: how to swap in your own sprites

Every picture in the game is a PNG in this folder. To use your own art, **save your PNG over the old one with exactly the same name and size**. Godot picks up the change by itself the next time you open or switch back to it.

Pixels stay sharp (no blurring), and the game screen is **480 × 270** pixels, shown 3× bigger in the window.

The bakery is drawn in an **isometric** ("2D that looks 3D") view. The floor is a grid of diamond tiles, each **32 × 16** pixels, so floor lines go 2 pixels across for every 1 pixel down. Draw objects to match those angles.

| File | Size (pixels) | What it is |
|---|---|---|
| `background.png` | 480 × 270 | The whole room: floor, walls, door, window, the conveyor belt, and the taped spots for future stations. |
| `oven.png` | 147 × 55 | 3 frames side by side, each 49 × 55: **cold**, **fire A**, **fire B** (fire A and B swap to flicker). |
| `baker_bear.png` | 64 × 24 | 4 frames, each 16 × 24: **standing**, **knead A**, **knead B**, **napping**. |
| `customer_mouse.png` | 32 × 16 | 2 walking frames, each 16 × 16, **facing left** (the game flips it to walk right). |
| `croissant.png` | 16 × 16 | The pastry, shown on the counter. |
| `counter.png` | 97 × 67 | The display counter between shop and kitchen. Croissants sit on its top. |
| `coin.png` | 16 × 16 | Coin icon next to your coin count. |
| `ui_panel.png` | 16 × 16 | Buttons and panels. It's a "9-slice": the outer 4 pixels on each side are the border, the middle gets stretched. |
| `ui_panel_hover.png` | 16 × 16 | Button when the mouse is over it. |
| `ui_panel_pressed.png` | 16 × 16 | Button while clicked. |
| `splash.png` | 160 × 160 | Shown on the loading screen. |
| `../icon.png` | 64 × 64 | The app icon. |

## Tips

- **Frames go left to right in one row**, all the same size, no gaps.
- Keep the **bottom of each character at the bottom of its frame**: the game stands characters on the floor by their feet.
- If you change the size of the oven or counter, open `scenes/main.tscn`, select it, and adjust **Offset** in the Inspector until it sits right on the floor.
- Want a different size or number of frames? Use the same name, then in Godot select the sprite in `scenes/main.tscn` and change **Hframes** in the Inspector (Animation section). Tell Claude and it can adjust the code for you too.
- To move things, open `scenes/main.tscn` and drag them in the 2D view.
