# Navigation Playground

![Navigation Playground](thumbnail.jpg)

A playground of seven stations around a central plaza and gates to two more scenes, seen from above as in an action
role-playing game. Click the ground and the hero walks there along a path the engine finds over its navigation mesh.
Around the hero, walkers show what the navigation can do: areas with costs, filters, islands, agents of two sizes,
ground that changes while the game runs, queries, paths searched in the background, links that climb, jump, drop and
teleport, and a crowd of agents that steer around each other. Past the gate, a scene loaded beside the playground
joins its mesh at the border, a path of most of a kilometer is found in under a millisecond, and the mesh of the
wilds is built around the hero as it walks. Past the second gate, the Crypt puts it together: ten packs of fifty
monsters chase the hero round doors, over burning ground and down from a balcony, drawn three ways that can be
compared as they play. A sample project for
[Unravel Engine](https://github.com/unravel-dev/UnravelEngine).

## Play

Clone this repository, or get it from the Samples page of the Unravel editor's start page, and open its folder in
the editor. Open `data/Scenes/Playground.spfb` and press Play; it is also the startup scene of a deployed build.

| Action | Keyboard and mouse | Touch |
|---|---|---|
| Walk somewhere | Left click on the ground; hold the button to steer | Tap the ground; hold to steer |
| Pull a lever | Click the lever: the hero walks up to it and pulls it | Tap the lever |
| Follow a signpost | Click the sign: the hero walks to where it points | Tap the sign |
| Move the camera nearer or further | Mouse wheel | - |
| Turn the camera around the hero | Q, E | - |
| Go to a station | 1 - 9, 0 goes back to the plaza | 1 - 9 and Plaza on the bar at the bottom |
| Call the pack, or send it home | P | Pack on the bar |
| Strike the monsters round the hero (Crypt) | Space | Strike on the bar |
| Switch how the monsters are made and drawn (Crypt) | M | Mode on the bar |
| Show the controls | F1 | Help on the bar |

The card at the bottom left describes the last path the hero searched: whether it is complete, partial or failed
and why, its length and cost, its corners, how many polygons the search looked at and how long it took, and the
ground the click was on.

## What it shows

### 1. Areas and Costs

A pond of Water (cost 3), a band of Mud (cost 4) and a Road around the field. Three walkers go between the same two
posts, each with its own `NavFilter`:

- The Walker uses the project's costs and goes round the pond.
- The Wader gives Water the cost of plain ground (`SetCost`) and walks straight through it.
- The Courier makes a meter of Road cost 0.3 and takes the long way round on the road, at a third of the cost.

Each label shows the length and the cost of its walker's path.

### 2. Islands and Reach

- A plateau has no way up: its top is an island of its own. `IsReachable` answers at once, without a search, and a
  path to it ends at the nearest point the start connects to, with the reason.
- A walled garden has one gateway, which a lever shuts with a sliding door. The door is a Nav Obstacle with Carve
  When Still on: while it slides, agents steer round it, and once it has stood still in the gateway for half a
  second, the tiles under it are built again from the voxel cache they keep, without the gateway. Every search keeps
  off the gateway from then on. Slid back out, the tiles are built again with the gateway open.
- Three lamps ask twice a second whether they can be walked to from a post, and turn red, with the reason, when
  they cannot.

### 3. Agent Types

The project has two agent types, Humanoid (radius 0.4 m) and Giant (radius 1.1 m), and the volume builds a mesh for
each. The door in the wall is 1.6 m wide: the Humanoid walks through it, and the Giant goes round by the wide gate.

### 4. Moving Areas

Burning ground (Fire, cost 20) slides across a paved field. Its Nav Area moves in play: the polygons it covers take
its area at once, without a rebuild, and three runners that search again four times a second turn aside. The paving
is a checkerboard of two areas, so its polygons are small and the fire marks only the ground it is on.

### 5. Queries

- Wanderers pick their next spot with `RandomPoint`.
- A sentry casts a ray over the mesh to the hero with `Navigation.Raycast`. Its beam turns red and stops where an
  edge of the mesh stops the walk, behind a crate.
- A scout runs to the nearest wall with `FindNearestEdge` when the hero comes close, and walks home when the hero
  leaves.

### 6. Paths in the Background

Twenty-four villagers ask for every path with `FindPathAsync` and `await` it: the frame never waits for a search.
The engine answers the waiting requests together at one point of the frame, several at once on worker threads. The
label counts the answers each second.

### 7. Links

Two terraces stand 1.6 m high with a 2 m gap between them. Nav Links join what the mesh does not:

- A ladder climbs the west terrace: a Climb link, both ways.
- A pad on the ground teleports onto the east terrace, one way.
- A Jump link crosses the gap. The Humanoid has Generate Links on, with a Max Jump of 1.5 m, so the build leaves the
  2 m gap out (the Path Probe's Links mode shows the jumps it turned down, with the reason) and makes a drop down
  every edge of the terraces, one way, for a fall of up to its Max Drop of 2 m.
- A lever turns the jump off with `NavLinkComponent.enabled`, and on again. No tile is rebuilt: the link's way is
  closed in place, and agents whose paths cross it search again.

Two porters carry loads between the ground and the terraces. Each crosses a link with the motion of its traversal,
and its label names the link it is on (`isOnLink`, `linkTraversal`).

### 8. Far Field

A gate north of the plaza leads to a second scene, `data/Scenes/FarField.spfb`. The gate's `FarGate` script loads it
with `Scene.LoadSceneAdditive` when the hero comes near, and unloads it with `Scene.UnloadScene` when the hero is back
on the plaza.

- The Far Field's volumes are on the same tile grid as the playground's. Their baked tiles load in the background
  and join the mesh a few each frame, the nearest the views first, and they join the playground's tiles at the
  border: a path from the plaza walks on into the Far Field.
- The Lanes: five walls, each open at one end, make the way from the gate to the far beacon about 660 m long. A
  signpost at the gate sends the hero there. Each tile keeps a small graph of what it costs to cross it from one
  border polygon to another. When the ends of a path are eight tiles or more apart, the search chooses the tiles to
  cross over these graphs, then finds the way inside them a few tiles at a time, so a long path stays within the
  Path Search Budget. The card shows a complete path, found in under a millisecond.
- The Wilds: a second volume, 128 m by 256 m, set to Built in Game, so nothing of it is baked. The hero has a
  Nav Build Around: the tiles within 32 m of the hero are built in the background while the game runs, and the
  ones farther than 48 m are dropped. A lamp in each tile burns green while its tile has a mesh, and a label counts
  them (`TileLamps`).

### 9. Crypt

A gate south of the plaza leads to `data/Scenes/Crypt.spfb`, loaded beside the playground like the Far Field: a
128 m square of rooms round a great hall, on the playground's tile grid. Ten packs of fifty monsters wait in the
side rooms and on a balcony along the hall (`Horde`).

- A pack wakes when the hero comes within 20 m of its camp, follows the hero with one shared search and gathers
  all round it; it goes home when the hero is 40 m away. Space strikes: the monsters within 3 m fall and come back
  at their camp ten seconds later, and those within 6 m are pushed away.
- The balcony's edge is 1.8 m high. Generate Links made drops along it, so the packs up there jump down to the
  hero; the steps at its ends lead back up.
- Four doors are Nav Obstacles slid by levers. Shut a door on a pack and it goes round by another doorway.
- Four patches of the hall's floor burn two at a time (`BurningGround`). Each is a Fire Nav Area saved switched
  off, so the bake leaves it out, and switched on in play: the polygons under it take the Fire area at once, and
  paths and packs go round it. A paved plate under each patch is baked as Paving, which costs what the floor
  costs, so the patch has polygons of its own and marks no more than itself.
- M switches how the 500 are made and drawn, keeping where they stand: a `NavGroup` per pack drawn with one
  `Graphics.DrawMeshInstanced` call per pack and no entities; a `NavGroup` per pack whose script moves an entity
  per member; or an entity per monster with a Nav Agent component. The card at the bottom right shows the mode,
  the monsters, the entities, the frame's time and the Horde script's own time. The crowd's step costs the same in
  all three; the entities cost the rest. In the desktop player at 2560 x 1440 without vsync, with two packs round
  the hero and the rest at their camps, a frame took 4.1 ms with instanced draws, 5.8 ms with a NavGroup moving
  entities and 5.9 ms with Nav Agents.

### Agents

The hero is a Nav Agent of the highest priority: the crowd walks it, every other agent gives way to it and nobody
pushes it. Each click still asks `FindPath` for the same path, to fill the HUD's card.

- A pack of sixty waits at the camp on the plaza. It is one `NavGroup`: its members are no entities, and the script
  reads all their positions with one `GetPositions` call and moves copies of a model to them. P sends the pack after
  the hero with `Follow`; it walks one shared search, gathers all round the hero and moves on when the hero
  does. P again sends each member home with `SetDestination`.
- At station 3 two porters carry loads back and forth through the 1.6 m door with `await MoveToAsync`. They start on
  opposite sides and meet in the door: each keeps to its right and they pass. Their labels show how each walk ended.

### In the editor

- The Navigation panel lists the volumes, builds them and picks the agent type whose mesh the Scene view draws,
  colored by area or by island. With Rebuild Automatically on, the tiles an edit changes are rebuilt as it is made.
- The Path Probe tool searches a path between two points in the Scene view with any agent type and areas kept off,
  and shows its corners, length and cost, and the area, cost and island of the ground under the mouse. Its Links
  mode draws the links of the mesh and the ones Generate Links turned down, and places a Nav Link with two clicks.
- A selected Nav Link shows handles at its two ends in the Scene view; the inspector notes an end too far from the
  mesh. Nav Obstacles and Nav Links show under Navigation in the Scene view's gizmo menu.
- The Tile Stage View shows how a tile of the mesh was built, stage by stage: voxels, regions, contours, polygons and
  detail.
- While the game plays, the Nav Agents gizmo of the Scene view draws the agents: a ring per agent colored by its
  status, and for the selected one its corners, velocities and neighbours.
- The Navigation panel shows each volume's memory: its mesh, the graphs its tiles keep for long paths and its
  voxel cache. The Far Field's Lanes Volume is baked in the editor; its Wilds Volume says Built in Game.
- Agents can drive all of it over the editor's MCP server: `nav_build`, `nav_find_path`, `nav_check_reachable`,
  `nav_sample_points`, `nav_get_islands`, `nav_get_tile` (with the tile's links and the links Generate Links
  turned down) and, in play, `nav_get_agents`.

## Screenshots

| | |
|---|---|
| ![Three walkers take three ways between the same posts](docs/screenshots/01-areas-and-costs.jpg) | ![The gate is closed and the garden lamp turns red](docs/screenshots/02-gate-closed.jpg) |
| ![Runners turn aside from the sliding fire](docs/screenshots/03-moving-fire.jpg) | ![The Giant goes round by the wide gate](docs/screenshots/04-agent-types.jpg) |
| ![The market crowd searches its paths in the background](docs/screenshots/05-async-market.jpg) | ![The Path Probe shows the Courier's way along the road in the editor](docs/screenshots/06-path-probe.jpg) |
| ![The pack gathers round the hero](docs/screenshots/07-pack.jpg) | ![Two porters pass each other at the narrow door](docs/screenshots/08-porters.jpg) |
| ![A porter jumps the gap between the terraces while the other drops down](docs/screenshots/09-links.jpg) | ![The Far Field is loaded beyond the gate](docs/screenshots/10-far-field-gate.jpg) |
| ![The hero walks the 650 m way through the Lanes to the far beacon](docs/screenshots/11-far-field-lanes.jpg) | ![The lamps of the Wilds burn in the tiles built around the hero](docs/screenshots/12-wilds.jpg) |
| ![Five hundred monsters gather round the hero in the great hall of the Crypt and keep off the burning patches](docs/screenshots/13-crypt.jpg) | |

## Project layout

| Path | What it holds |
|---|---|
| `data/Scenes/Playground.spfb` | The playground: plaza, seven stations, the gates to the Far Field and the Crypt, the Nav Mesh Volume, the hero, the pack and the HUD. |
| `data/Scenes/FarField.spfb` | The Far Field, loaded beside the playground: the Lanes and the Wilds, each with its own volume. |
| `data/Scenes/Crypt.spfb` | The Crypt, loaded beside the playground: rooms, the great hall, the balcony, doors, burning ground and the horde. |
| `data/Scripts/Core` | `Hero` (click to walk), `PathWalker` (follows a path's corners), `PathDots` (draws a path), `FollowCamera`, `Station`, `Hud`, `Lever`, `FloatingLabel` |
| `data/Scripts/Agents` | `Pack` (a `NavGroup` that follows the hero), `Porter` (a Nav Agent that walks with `MoveToAsync`) |
| `data/Scripts/Stations` | `FilterWalker`, `ReachLamp`, `SlidingArea`, `Wanderer`, `Sentry`, `CoverSeeker`, `AsyncMarket`, `FarGate`, `Signpost`, `TileLamps` |
| `data/Scripts/Crypt` | `Horde` (ten packs in three modes, strike), `BurningGround` (patches that burn in turn) |
| `data/UI/Hud.rhtml`, `Hud.rcss` | The HUD: title, station card, last path search, controls. |
| `settings/settings.cfg` | The project's agent types and areas, under Navigation in Project Settings. |

The scripts are in the namespace `NavigationSample`.

## How it was built

The scene was built through the editor's MCP server, not by hand: a script per station created its entities,
components and materials, then waited for the navigation mesh, played the scene and captured it to check that each
station behaves.

## Platforms

| Profile | Notes |
|---|---|
| Desktop | Windows or Linux, as the editor runs on. |
| Android | Phones and tablets: tap to walk, and the bar at the bottom goes to the stations. |
| Web | Browsers with WebGPU or WebGL 2. |

Deploy from the editor's Deploy window with a profile from `profiles/`.

## Credits

The floor textures were generated for this sample. Code and all other content are under the MIT license in
[LICENSE](LICENSE).
