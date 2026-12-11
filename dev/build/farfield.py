"""Station 8: the gate on the playground's north edge and the Far Field scene beyond it.

    python build/farfield.py scene      build the Far Field scene from scratch and save it (opens it)
    python build/farfield.py gate       build the gate in the playground and give the hero its Nav Build Around (opens it)

The Far Field lies north of the playground, past z = 64, where the playground's tiles end. It holds two volumes: the
Lanes, baked in the editor, and the Wilds, built in the game around the hero. Its floor starts under the playground's
edge, so its tiles and the playground's meet at the border with ground on both sides.
"""
import random
import sys

import lib
from lib import NS, empty, prim

PLAYGROUND = 'Scenes/Playground'
FAR_FIELD = 'Scenes/FarField'
FAR_FIELD_ASSET = 'app:/data/Scenes/FarField.spfb'

# The tiles are 16 m; the Lanes take tiles x -4..3 and the Wilds tiles x 4..11, both z 4..19.
TILE = 16.0
LANES_X = (-64.0, 64.0)
WILDS_X = (64.0, 192.0)
FIELD_Z = (64.0, 320.0)
# Walls across the Lanes, each with its gap at the end opposite the last one's.
LANE_WALLS = (106.0, 148.0, 190.0, 232.0, 274.0)
LANE_GAP = 8.0
WALL_HEIGHT = 2.5
BEACON = (0.0, 300.0)
# How wide the way from the first lane into the Wilds is.
WILDS_WAY = 16.0
# The follow camera's up, as it looks down at 52 degrees: labels stacked along it stay apart on the screen.
CAMERA_UP = (0.0, 0.62, 0.79)


def stacked(base, steps):
    """A point steps meters up the screen from base, for the follow camera's usual view."""
    return [base[i] + CAMERA_UP[i] * steps for i in range(3)]


def lanes_rocks(rng):
    """Rocks in a jittered grid over the Lanes, clear of the walls, the way in and the beacon."""
    rocks = []
    step = 10.0
    z = FIELD_Z[0] + step * 0.5
    while z < FIELD_Z[1]:
        x = LANES_X[0] + step * 0.5
        while x < LANES_X[1]:
            px = x + rng.uniform(-3.0, 3.0)
            pz = z + rng.uniform(-3.0, 3.0)
            near_wall = any(abs(pz - wall) < 3.5 for wall in LANE_WALLS)
            near_way_in = abs(px) < 10.0 and pz < FIELD_Z[0] + 14.0
            near_beacon = abs(px - BEACON[0]) < 10.0 and abs(pz - BEACON[1]) < 10.0
            if not (near_wall or near_way_in or near_beacon):
                rocks.append((px, pz, rng.uniform(1.2, 2.4), rng.uniform(1.2, 2.4), rng.uniform(0.0, 90.0)))
            x += step
        z += step
    return rocks


def wilds_rocks(rng):
    """Two rocks in each tile of the Wilds, off its middle, where its lamp stands."""
    rocks = []
    for tx in range(int((WILDS_X[1] - WILDS_X[0]) / TILE)):
        for tz in range(int((FIELD_Z[1] - FIELD_Z[0]) / TILE)):
            cx = WILDS_X[0] + (tx + 0.5) * TILE
            cz = FIELD_Z[0] + (tz + 0.5) * TILE
            for dx, dz in ((4.5, -3.5), (-4.0, 4.5)):
                rocks.append((cx + dx + rng.uniform(-1.5, 1.5), cz + dz + rng.uniform(-1.5, 1.5),
                              rng.uniform(1.4, 3.0), rng.uniform(1.4, 3.0), rng.uniform(0.0, 90.0)))
    return rocks


def build_ground(b):
    # The floor runs from the field's south edge to past the north wall, 5 cm below the playground's. A strip of it
    # reaches under the playground's edge, so the Lanes' first tiles have ground right to the border.
    floor_x = (LANES_X[0] - 6.0, WILDS_X[1] + 4.0)
    floor_z = (FIELD_Z[0], FIELD_Z[1] + 4.0)
    b.create([prim('Far Floor', 'cube', [(floor_x[0] + floor_x[1]) * 0.5, -0.55, (floor_z[0] + floor_z[1]) * 0.5],
                   [floor_x[1] - floor_x[0], 1.0, floor_z[1] - floor_z[0]], material='Floor Grid'),
              prim('Far Floor Seam', 'cube', [(LANES_X[0] + LANES_X[1]) * 0.5, -0.55, FIELD_Z[0] - 4.0],
                   [LANES_X[1] - LANES_X[0], 1.0, 8.0], material='Floor Grid')])
    b.components([('Far Floor', 'Physics'), ('Far Floor Seam', 'Physics')])
    b.props([('Far Floor', 'Physics', lib.static_box()), ('Far Floor Seam', 'Physics', lib.static_box())])


def build_walls(b):
    h = WALL_HEIGHT
    lane_width = LANES_X[1] - LANES_X[0]
    for index, z in enumerate(LANE_WALLS):
        # The first wall's gap is at the east end, the next one's at the west, and so on.
        length = lane_width - LANE_GAP
        x = LANES_X[0] + length * 0.5 if index % 2 == 0 else LANES_X[1] - length * 0.5
        lib.solid(b, 'Lane Wall %d' % (index + 1), [x, h * 0.5, z], [length, h, 1.0], 'Stone Dark')
    field_length = FIELD_Z[1] - FIELD_Z[0]
    middle_z = (FIELD_Z[0] + FIELD_Z[1]) * 0.5
    lib.solid(b, 'Wall West', [LANES_X[0] - 0.5, h * 0.5, middle_z], [1.0, h, field_length], 'Stone')
    # The way into the Wilds is at the east end of the first lane, south of this wall.
    between_z = (FIELD_Z[0] + WILDS_WAY, FIELD_Z[1])
    lib.solid(b, 'Wall Between', [LANES_X[1] + 0.5, h * 0.5, (between_z[0] + between_z[1]) * 0.5],
              [1.0, h, between_z[1] - between_z[0]], 'Stone')
    lib.solid(b, 'Wall East', [WILDS_X[1] - 0.5, h * 0.5, middle_z], [1.0, h, field_length], 'Stone')
    lib.solid(b, 'Wall North', [(LANES_X[0] + WILDS_X[1]) * 0.5, h * 0.5, FIELD_Z[1] + 0.5],
              [WILDS_X[1] - LANES_X[0] + 1.0, h, 1.0], 'Stone')


def build_rocks(b, key, rocks):
    """Rocks the mesh is built around, under one parent."""
    items = []
    for index, (x, z, sx, sz, yaw) in enumerate(rocks):
        height = 1.2 + (index % 3) * 0.4
        items.append(prim('%s %d' % (key, index + 1), 'cube', [x, height * 0.5, z], [sx, height, sz], [0, yaw, 0],
                          material='Stone', parent=key))
    b.create([empty(key, [0, 0, 0])])
    b.create(items)
    b.components([(item['key'], 'Physics') for item in items])
    b.props([(item['key'], 'Physics', lib.static_box()) for item in items])


def sign(b, key, position, caption, target_name):
    """A signpost: clicked, the hero walks to the entity named target_name."""
    b.create([
        empty(key, position),
        prim(key + ' Post', 'cylinder', [0, 1.0, 0], [0.18, 2.0, 0.18], material='Wood', parent=key),
        prim(key + ' Board', 'cube', [0, 1.8, 0], [1.6, 0.6, 0.12], material='Paint Yellow', parent=key),
    ])
    b.components([(key, 'Script', NS + 'Signpost'), (key + ' Board', 'Physics')])
    b.props([(key, 'Script', NS + 'Signpost', {'targetName': target_name}),
             (key + ' Board', 'Physics', lib.static_box())])
    lib.floating_label(b, key + ' Label', [position[0], 3.0, position[2]], caption, None, cap_height=0.36,
                       area=(7, 1.2), color=(1, 0.9, 0.4, 1))


def build_lanes(b):
    sign(b, 'Sign To Beacon', [5.0, 0, FIELD_Z[0] + 6.0], 'Click the sign: walk the lanes to the far beacon.',
         'Far Beacon')
    b.create([
        empty('Far Beacon', [BEACON[0], 0, BEACON[1]]),
        prim('Far Beacon Light', 'cylinder', [0, 3.0, 0], [0.4, 6.0, 0.4], material='Lamp Green', parent='Far Beacon'),
        prim('Far Beacon Ring', 'cylinder', [0, 0.02, 0], [3.0, 0.04, 3.0], material='Marker', parent='Far Beacon'),
    ])
    sign(b, 'Sign To Gate', [BEACON[0] + 5.0, 0, BEACON[1]], 'Click the sign: walk back to the gate.',
         'Far Gate Viewpoint')
    base = [-14.0, 2.0, FIELD_Z[0] + 10.0]
    lib.floating_label(b, 'Lanes Label', stacked(base, 2.4), 'THE LANES', None, cap_height=0.7, area=(10, 1.2))
    lib.floating_label(b, 'Lanes Detail', base,
                       'Five walls, each open at one end: the way to the far beacon winds for most of a kilometer. '
                       'The search chooses the tiles to cross over the graphs of the tiles, then finds the way '
                       'inside them a few tiles at a time.', None, cap_height=0.34, area=(12, 2.6),
                       color=(0.9, 0.92, 0.95, 1))
    lib.floating_label(b, 'Beacon Label', [BEACON[0], 7.0, BEACON[1]], 'THE FAR BEACON', None, cap_height=0.5,
                       area=(8, 1.0))


def build_wilds(b):
    lamps = []
    for tx in range(int((WILDS_X[1] - WILDS_X[0]) / TILE)):
        for tz in range(int((FIELD_Z[1] - FIELD_Z[0]) / TILE)):
            cx = WILDS_X[0] + (tx + 0.5) * TILE
            cz = FIELD_Z[0] + (tz + 0.5) * TILE
            lamps.append(prim('Tile Lamp %d %d' % (tx, tz), 'cylinder', [cx, 0.6, cz], [0.5, 1.2, 0.5],
                              material='Stone Dark', parent='Tile Lamps'))
    b.create([empty('Tile Lamps', [0, 0, 0])])
    b.create(lamps)
    base = [WILDS_X[0] + 12.0, 2.0, FIELD_Z[0] + 4.0]
    lib.floating_label(b, 'Wilds Label', stacked(base, 3.6), 'THE WILDS', None, cap_height=0.7, area=(10, 1.2))
    lib.floating_label(b, 'Wilds Detail', stacked(base, 1.4),
                       'Built in the game, around the hero: a tile is built when the hero comes within 32 m of it '
                       'and dropped when the hero is 48 m away. A lamp burns in each tile that has a mesh.', None,
                       cap_height=0.34, area=(12, 2.6), color=(0.9, 0.92, 0.95, 1))
    lib.floating_label(b, 'Wilds Count', base, 'No tile of the Wilds is built.', None, cap_height=0.36,
                       area=(12, 1.0), color=(0.55, 1.0, 0.55, 1))
    b.components([('Tile Lamps', 'Script', NS + 'TileLamps')])
    b.props([('Tile Lamps', 'Script', NS + 'TileLamps', {
        'lit': lib.MAT + 'Lamp Green.mat', 'unlit': lib.MAT + 'Stone Dark.mat', 'label': '@Wilds Count'})])


def build_volumes(b):
    middle_z = (FIELD_Z[0] + FIELD_Z[1]) * 0.5
    depth = FIELD_Z[1] - FIELD_Z[0] - 1.0
    width = LANES_X[1] - LANES_X[0] - 1.0
    # Half a metre inside the tiles they own on every side: each covers its own tiles and none of its neighbours'.
    b.create([empty('Lanes Volume', [(LANES_X[0] + LANES_X[1]) * 0.5, 5.0, middle_z]),
              empty('Wilds Volume', [(WILDS_X[0] + WILDS_X[1]) * 0.5, 5.0, middle_z])])
    b.components([('Lanes Volume', 'Nav Mesh Volume'), ('Wilds Volume', 'Nav Mesh Volume')])
    common = {'agent_types': {'bits': lib.ALL_AGENTS}, 'geometry': 'colliders', 'runtime_updates': 'off',
              'detail': 'standard'}
    b.props([('Lanes Volume', 'Nav Mesh Volume', dict(common, size=[width, 14.0, depth], bake='in_editor')),
             ('Wilds Volume', 'Nav Mesh Volume', dict(common, size=[width, 14.0, depth], bake='in_game'))])


def build_scene():
    # A scene loaded beside the playground brings no camera, sky or post-processing of its own.
    lib.call('scene_new_from_preset', {'preset': 'low', 'force': True})
    for name in ('Volume Global', 'Reflection Probe  Global', 'Sky & Directional Light', 'Main Camera'):
        lib.delete_named(name)
    rng = random.Random(8)
    b = lib.Builder('Far Field')
    build_ground(b)
    build_walls(b)
    build_rocks(b, 'Lanes Rocks', lanes_rocks(rng))
    build_rocks(b, 'Wilds Rocks', wilds_rocks(rng))
    build_lanes(b)
    build_wilds(b)
    build_volumes(b)
    lib.call('scene_save', {'key': FAR_FIELD})
    print('far field built')


def build_gate():
    lib.call('scene_open', {'key': PLAYGROUND})
    camera = lib.camera_id()
    b = lib.Builder('Station - Far Field', (0, 0, 58), 0)
    b.ids['Station'] = b.root
    h = 4.0
    b.create([empty('Far Gate Viewpoint', [0, 0, -5.0])])
    lib.solid(b, 'Gate Pillar West', [-4.0, h * 0.5, 0], [1.0, h, 1.0], 'Stone')
    lib.solid(b, 'Gate Pillar East', [4.0, h * 0.5, 0], [1.0, h, 1.0], 'Stone')
    b.create([prim('Gate Lintel', 'cube', [0, h + 0.3, 0], [9.0, 0.6, 1.0], material='Paint Teal')])
    lib.floating_label(b, 'Sign', [0, h + 2.4, 0.8], '8. FAR FIELD', camera, cap_height=0.55, area=(10, 1.0))
    lib.floating_label(b, 'Gate State', [0, h + 1.3, 0.0], '', camera, cap_height=0.32, area=(11, 1.2),
                       color=(0.9, 0.92, 0.95, 1))
    home = lib.find('Home')[0]
    b.components([('Station', 'Script', NS + 'Station'), ('Station', 'Script', NS + 'FarGate')])
    b.props([
        ('Station', 'Script', NS + 'Station', {
            'order': 8, 'title': 'Far Field',
            'description': 'A second scene, loaded beside the playground as you come to the gate: its baked tiles go '
                           'in a few a frame, the nearest first, and join the playground\'s at the border. Past it, '
                           'the Lanes wind for most of a kilometer, and the Wilds are built in the game around the '
                           'hero.',
            'tryText': 'Walk through the gate and click the sign: the search finds the way to the far beacon over the '
                       'tiles\' graphs. Then walk into the Wilds and watch the lamps light up around the hero.',
            'viewpoint': '@Far Gate Viewpoint', 'radius': 12.0}),
        ('Station', 'Script', NS + 'FarGate', {
            'farField': FAR_FIELD_ASSET, 'loadRadius': 14.0, 'home': home, 'unloadRadius': 16.0,
            'label': '@Gate State'}),
    ])
    # The hero keeps the Wilds' tiles built around it.
    hero = lib.find('Hero')[0]
    components = lib.call('scene_get_entities_batch', {'entity_ids': [hero], 'detail': 'components'})
    if 'Nav Build Around' not in components['entities'][0].get('components', []):
        lib.call('scene_add_components_batch', {'items': [{'entity_id': hero, 'component': 'Nav Build Around'}]})
    lib.call('scene_set_component_properties_batch', {'items': [
        {'entity_id': hero, 'component': 'Nav Build Around', 'properties': {'build_radius': 32.0, 'drop_radius': 48.0}}]})
    welcome = lib.find('Welcome Detail')[0]
    lib.call('scene_set_component_properties_batch', {'items': [
        {'entity_id': welcome, 'component': 'Text', 'properties': {
            'text': lib.WELCOME_DETAIL}}]})
    lib.call('scene_save', {})
    print('gate built')


if __name__ == '__main__':
    what = sys.argv[1] if len(sys.argv) > 1 else ''
    if what == 'scene':
        build_scene()
    elif what == 'gate':
        build_gate()
    else:
        print(__doc__)
