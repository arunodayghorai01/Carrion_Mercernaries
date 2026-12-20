# Battlefield models

First visual pass, 20 December 2026. Original procedural geometry, material patterns and raster output created for The Carrion Company. No external models, textures or concept PNGs were incorporated. Treat these as prototype assets for review.

The seven PNGs and anchors.json are the runtime files. Each anchor is the pixel coordinate of the ground origin measured from the top left. Keep these files together. To rebuild from the project root, install the optional art tools and run the baker.

```powershell
./.venv/Scripts/python.exe -m pip install -e ".[art]"
./.venv/Scripts/python.exe assets/environment/models/bake.py
```

Edit the Z-up meshes in bake.py. The baker projects triangles through an orthographic camera, resolves depth per sample, applies deterministic material grain and directional lighting, and downsamples 2x. NumPy is required only to regenerate the sprites. Restart the game after rebuilding to refresh the cache.

On named maps, Tree uses oak or pine, Rock uses a small peak and raised open ground uses translucent hill relief. Cart and Wreck occupy their existing paired cells. House uses one burnt ruin centred across the existing footprint with rubble at each cell. Road texture follows connected hex centres with two wheel ruts and scattered gravel. All decoration uses the terrain renderer. The simulation remains responsible for movement, cover and sight.

Inspect Merchant's Road seed 3 and Crow's End Village for footprint alignment and Blackwood Forest for crowded trees. Next review overlapping crowns, hill readability and road junctions at various zoom levels. No free camera or live mesh loading is included.
