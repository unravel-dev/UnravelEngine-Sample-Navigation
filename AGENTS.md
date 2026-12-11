# Agent instructions

Read [.agents/UNRAVEL.md](.agents/UNRAVEL.md) first: it holds the engine's rules for this project.

Add this project's own rules below.

## This sample

- Scripts live in the namespace `NavigationSample`: what every station uses in `data/Scripts/Core`, one script per
  behaviour in `data/Scripts/Stations`.
- Nav Areas store the index of their area: add new areas at the end of Project Settings > Navigation > Areas, never
  between or before the ones there, or every Nav Area in the scene changes its ground.
- Areas cost at least 1 in Project Settings. A walker that prefers some ground lowers its cost in its own `NavFilter`
  (`SetCost`), as the Courier does with the Road.
- A Nav Area that moves in play changes the ground without a rebuild: the gate and the fire work this way. Ground that
  changes for good is rebuilt in the editor, where the mesh is baked.
- Paths are drawn with copies of a dot entity (`PathDots`), not gizmos, so they show in a deployed game too.
- Walkers follow their path's corners with `PathWalker`; they do not avoid each other.
- The station text in `Station` components is what the HUD shows: full sentences, in plain ASCII.
- The Far Field (`dev/build/farfield.py`) is its own scene on the playground's tile grid. Its floor is 5 cm below
  the playground's and reaches under the playground's edge, so the tiles join at the border; keep both on the
  grid when either moves. Run `farfield.py scene` before `farfield.py gate`, and save each scene after its
  navigation is ready, so the bake key is saved with it.
- The Crypt (`dev/build/crypt.py`) is built the same way: `crypt.py scene`, then `crypt.py gate`. Its fire patches
  are saved switched off so the bake leaves them out; `BurningGround` switches them on in play. The paved plates
  under them are baked as Paving so each patch has polygons of its own: keep a plate under every patch.
- The Horde draws its monsters from the template's first model child: in the instanced mode only that mesh is
  drawn, so the template has one model.
