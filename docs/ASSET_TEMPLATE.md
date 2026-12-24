# Reusable Asset Package

Example: `assets/weapons/weapon_slug/`

```text
weapon_slug/
├── source/       # Editable .blend/source files
├── godot/        # Reusable .tscn, .glb, scripts, resources
├── textures/     # Required textures
├── previews/     # Useful renders/screenshots
└── README.md     # Purpose, scale, dependencies, validation
```

Use only folders the asset needs.

Asset README fields: Asset ID; category; purpose; root scene; source; scale and pivot; dependencies; collision approach; performance notes; validation checks/outcomes; status (in_progress / blocked / ready).
