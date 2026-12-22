# Rollaway

A mobile-first red ball platformer. HTML5 Canvas and plain JavaScript modules:
no dependencies, no build step, no image or audio files.

## Run it

```bash
cd red-ball-game
python3 serve.py          # or: npm start
```

Open http://localhost:8000. Use `python3 serve.py 9000` for another port.

### On an Android phone (same Wi-Fi)

1. Start the server as above. It prints a line such as `Phone, same Wi-Fi: http://192.168.1.23:8000`.
2. Type that address into Chrome on the phone, including `http://`.
3. Tap Play. The game goes full screen and turns to landscape where the browser allows it.

If it does not load: allow Python through the computer's firewall for private
networks, and check that the phone is not on a guest network or mobile data.

## Controls

| | Touch | Keyboard |
|---|---|---|
| Move | Arrow buttons (thumb can slide between them) | Arrow keys, A / D |
| Jump | Anywhere on the right half; hold to go higher | Space, W, Up |
| Pause / restart / mute | On-screen menu | P or Esc / R / M |

## Tests

```bash
npm test    # Node 20 or newer
```

They run the real physics without a browser. One is a bot that must finish every
level using only left, right and jump.

## Structure

```
index.html, css/      page, menus, HUD, touch buttons
serve.py              development server
src/main.js           loop, screens, reactions to game events
src/config.js         every number that affects game feel
src/world.js          the simulation: ball, crates, platforms, enemies (no DOM)
src/physics.js        collision maths and terrain
src/levels/           level data; index.js sets the order
src/render/           background, terrain, sprites, renderer
src/camera.js  input.js  audio.js  particles.js  storage.js  ui.js
tests/                physics tests and the bot
```

## Add a level

Copy `src/levels/level1.js`, edit the data and add it to `src/levels/index.js`.
The level select, unlocking, "Next level" and the bot test pick it up.

Fonts: Lilita One and Fredoka, SIL Open Font License (see `assets/fonts`).
