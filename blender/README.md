# Blender Workspace

- source/: editable Blender projects when a shared source workspace is useful.
- exported/: interchange exports produced from Blender.

For an asset-specific delivery, prefer keeping its .blend file and export alongside its package under assets/<category>/<asset_id>/. Avoid duplicate competing copies. Use glTF 2.0 binary (.glb) by default for Godot integration unless the asset requires another format.
