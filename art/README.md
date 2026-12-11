# Art: how to swap in your own sprites

Every picture in the game is a PNG in this folder. To use your own art, **save your PNG over the old one with exactly the same name and size**. Godot picks up the change by itself the next time you open or switch back to it.

Pixels stay sharp (no blurring), and the game screen is **480 × 270** pixels, shown 3× bigger in the window.

| File | Size (pixels) | What it is |
|---|---|---|
| `background.png` | 480 × 270 | The whole bakery room. The floor line is at y = 230. |
| `oven.png` | 144 × 48 | 3 frames side by side, each 48 × 48: **cold**, **fire A**, **fire B** (fire A and B swap to flicker). |
| `baker_bear.png` | 64 × 24 | 4 frames, each 16 × 24: **standing**, **knead A**, **knead B**, **napping**. |
| `customer_mouse.png` | 32 × 16 | 2 walking frames, each 16 × 16, **facing left** (the game flips it to walk right). |
| `croissant.png` | 16 × 16 | The pastry, shown on the counter. |
| `counter.png` | 96 × 40 | The display counter. Croissants sit on its top edge. |
| `coin.png` | 16 × 16 | Coin icon next to your coin count. |
| `ui_panel.png` | 16 × 16 | Buttons and panels. It's a "9-slice": the outer 4 pixels on each side are the border, the middle gets stretched. |
| `ui_panel_hover.png` | 16 × 16 | Button when the mouse is over it. |
| `ui_panel_pressed.png` | 16 × 16 | Button while clicked. |
| `splash.png` | 160 × 160 | Shown on the loading screen. |
| `../icon.png` | 64 × 64 | The app icon. |

## Tips

- **Frames go left to right in one row**, all the same size, no gaps.
- Keep the **bottom of each character at the bottom of its frame**: the game stands characters on the floor by their feet.
- Want a different size or number of frames? Use the same name, then in Godot select the sprite in `scenes/main.tscn` and change **Hframes** in the Inspector (Animation section). Tell Claude and it can adjust the code for you too.
- To move things, open `scenes/main.tscn` and drag them in the 2D view.
