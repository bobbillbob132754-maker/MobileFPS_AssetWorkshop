# BAT CITY — Brick Knight (prototype 01)

A small original brick-built superhero driving prototype using Three.js. It is deliberately isolated from the existing Godot workshop.

## Browser preview
Open `index.html` from a static web server. The page imports Three.js 0.170 from jsDelivr. Controls: WASD / arrow keys, or the on-screen steering, DRIVE, BRAKE and BOOST buttons. Mobile browsers require network access for the Three.js CDN.

## Blender asset source
Run from this directory with Blender 4.x:

```bash
blender -b -P blender/generate_batmobile.py
```

The script creates and exports `batmobile_brickknight.glb` in the current working directory. This is a procedural starting asset; the browser prototype currently uses its own Three.js model while the Blender asset is developed.

## Status
Prototype only: driving and a procedural city are implemented. It is not yet a complete story game, and the browser scene has not been tested on a physical phone in this commit.