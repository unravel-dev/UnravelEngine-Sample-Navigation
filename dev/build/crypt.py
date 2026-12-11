"""Station 9: the gate on the playground's south edge and the Crypt scene beyond it.

    python build/crypt.py scene      build the Crypt scene from scratch and save it (opens it)
    python build/crypt.py gate       build the gate in the playground (opens it)

The Crypt lies south of the playground, past z = -64, where the playground's tiles end: 128 m by 128 m of rooms
round a great hall, in tiles x -4..3 and z -12..-5. Ten packs of fifty monsters wait in the rooms and on the balcony
over the hall. The hall's floor burns in patches, four doors shut with levers, and the balcony's edge is a drop the
monsters take to reach the hero.
"""
import sys

import lib
from lib import NS, empty, prim

PLAYGROUND = 'Scenes/Playground'
CRYPT = 'Scenes/Crypt'
CRYPT_ASSET = 'app:/data/Scenes/Crypt.spfb'

X = (-64.0, 64.0)
Z = (-192.0, -64.0)
WALL_HEIGHT = 3.0
# The balcony along the hall's south side: its top and where its edge is.
BALCONY_TOP = 1.8
BALCONY_EDGE = -160.0
# The steps up to the balcony, at each end of its edge: their rise and depth.
STEP_RISE = 0.3
STEP_DEPTH = 1.6
# Where each pack waits.
CAMPS = {
    'North West': (-48.0, 0.0, -80.0), 'North East': (48.0, 0.0, -80.0),
    'West': (-48.0, 0.0, -112.0), 'East': (48.0, 0.0, -112.0),
    'South West Hall': (-48.0, 0.0, -144.0), 'South East Hall': (48.0, 0.0, -144.0),
    'South West': (-48.0, 0.0, -176.0), 'South East': (48.0, 0.0, -176.0),
    'Balcony West': (-16.0, BALCONY_TOP, -168.0), 'Balcony East': (16.0, BALCONY_TOP, -168.0),
}
# Patches of the hall's floor that burn in turn.
FIRE_PATCHES = ((0.0, -108.0), (-20.0, -128.0), (20.0, -128.0), (0.0, -146.0))
FIRE_SIZE = 8.0
# The doors: the wall they are in (its x), the middle of the doorway along z, and where the lever stands.
DOORS = (
    ('Door North West', -32.0, -80.0, (-29.5, -75.0)),
    ('Door West', -32.0, -112.0, (-29.5, -107.0)),
    ('Door North East', 32.0, -80.0, (29.5, -75.0)),
    ('Door South East', 32.0, -144.0, (29.5, -139.0)),
)
DOORWAY = 4.0
# Lower than the wall, so a door that waits inside it does not show through its top.
DOOR_HEIGHT = 2.8
# The follow camera's up, as it looks down at 52 degrees: labels stacked along it stay apart on the screen.
CAMERA_UP = (0.0, 0.62, 0.79)


def stacked(base, steps):
    """A point steps meters up the screen from base, for the follow camera's usual view."""
    return [base[i] + CAMERA_UP[i] * steps for i in range(3)]


def segments(start, end, gaps):
    """The stretches of a wall from start to end with the gaps (a, b) left open."""
    pieces = []
    at = start
    for a, b in sorted(gaps):
        if a > at:
            pieces.append((at, a))
        at = max(at, b)
    if end > at:
        pieces.append((at, end))
    return pieces


def wall_along_z(b, key, x, z_from, z_to, gaps=()):
    for index, (a, c) in enumerate(segments(z_from, z_to, gaps)):
        lib.solid(b, '%s %d' % (key, index + 1), [x, WALL_HEIGHT * 0.5, (a + c) * 0.5], [1.0, WALL_HEIGHT, c - a],
                  'Stone', parent='Walls')


def wall_along_x(b, key, z, x_from, x_to, gaps=()):
    for index, (a, c) in enumerate(segments(x_from, x_to, gaps)):
        lib.solid(b, '%s %d' % (key, index + 1), [(a + c) * 0.5, WALL_HEIGHT * 0.5, z], [c - a, WALL_HEIGHT, 1.0],
                  'Stone', parent='Walls')


def doorway(middle):
    return (middle - DOORWAY * 0.5, middle + DOORWAY * 0.5)


def build_ground(b):
    # The floor is 5 cm below the playground's. A strip of it reaches under the playground's edge, so the Crypt's
    # first tiles have ground right to the border.
    b.create([prim('Crypt Floor', 'cube', [0.0, -0.55, (Z[0] - 2.0 + Z[1]) * 0.5],
                   [X[1] - X[0] + 4.0, 1.0, Z[1] - Z[0] + 2.0], material='Crypt Floor'),
              prim('Crypt Floor Seam', 'cube', [0.0, -0.55, Z[1] + 4.0], [X[1] - X[0], 1.0, 8.0],
                   material='Crypt Floor')])
    b.components([('Crypt Floor', 'Physics'), ('Crypt Floor Seam', 'Physics')])
    b.props([('Crypt Floor', 'Physics', lib.static_box()), ('Crypt Floor Seam', 'Physics', lib.static_box())])


def build_walls(b):
    b.create([empty('Walls', [0, 0, 0])])
    # The outer walls; the north one has the way in from the playground.
    wall_along_x(b, 'North Wall', Z[1] - 0.5, X[0], X[1], [(-4.0, 4.0)])
    wall_along_x(b, 'South Wall', Z[0] + 0.5, X[0], X[1])
    wall_along_z(b, 'West Wall', X[0] + 0.5, Z[0], Z[1])
    wall_along_z(b, 'East Wall', X[1] - 0.5, Z[0], Z[1])
    # The walls between the side rooms and the halls, with their doorways.
    wall_along_z(b, 'Inner West Wall', -32.0, Z[0] + 1.0, Z[1] - 1.0,
                 [doorway(-80.0), doorway(-112.0), doorway(-144.0)])
    wall_along_z(b, 'Inner East Wall', 32.0, Z[0] + 1.0, Z[1] - 1.0,
                 [doorway(-80.0), doorway(-112.0), doorway(-144.0)])
    # The walls between the rooms of each side, and between the entry and the great hall.
    for z in (-96.0, -128.0, -160.0):
        wall_along_x(b, 'West Rooms Wall %d' % -z, z, X[0] + 1.0, -32.5, [doorway(-48.0)])
        wall_along_x(b, 'East Rooms Wall %d' % -z, z, 32.5, X[1] - 1.0, [doorway(48.0)])
    wall_along_x(b, 'Great Hall Wall', -96.0, -31.5, 31.5, [(-5.0, 5.0)])


def build_hall(b):
    """Pillars in the great hall, and the balcony along its south side with steps up at each end."""
    b.create([empty('Hall', [0, 0, 0])])
    for index, (x, z) in enumerate(((-12.0, -116.0), (12.0, -116.0), (-12.0, -140.0), (12.0, -140.0))):
        lib.solid(b, 'Pillar %d' % (index + 1), [x, WALL_HEIGHT * 0.5, z], [2.4, WALL_HEIGHT, 2.4], 'Stone Dark',
                  parent='Hall')
    depth = BALCONY_EDGE - (Z[0] + 1.0)
    bottom = -0.5
    lib.solid(b, 'Balcony', [0.0, (BALCONY_TOP + bottom) * 0.5, (BALCONY_EDGE + Z[0] + 1.0) * 0.5],
              [63.0, BALCONY_TOP - bottom, depth], 'Stone Dark', parent='Hall')
    steps = int(round(BALCONY_TOP / STEP_RISE)) - 1
    for side, x in (('West', -29.0), ('East', 29.0)):
        for i in range(steps):
            top = STEP_RISE * (i + 1)
            near = BALCONY_EDGE + STEP_DEPTH * (steps - i)
            far = near - STEP_DEPTH
            lib.solid(b, 'Steps %s %d' % (side, i + 1), [x, (top + bottom) * 0.5, (near + far) * 0.5],
                      [5.0, top - bottom, STEP_DEPTH], 'Stone', parent='Hall')


def build_fire(b):
    """Paved plates in the hall's floor, and the fire that breaks out on them in turn."""
    # A lit patch gives its area to the polygons it covers, and a polygon takes it whole. Each plate is baked as
    # Paving, which costs what the floor costs, so the plate has polygons of its own and the fire marks only those.
    b.create([empty('Plates', [0, 0, 0])])
    for index, (x, z) in enumerate(FIRE_PATCHES):
        key = 'Plate %d' % (index + 1)
        b.create([empty(key, [x, 0, z], parent='Plates'),
                  prim(key + ' Stones', 'cube', [0, 0.01, 0], [FIRE_SIZE, 0.02, FIRE_SIZE], material='Stone Dark',
                       parent=key)])
        b.components([(key, 'Nav Area')])
        b.props([(key, 'Nav Area', {'mode': 'mark_volume', 'area': {'index': lib.AREAS['Paving']}, 'shape': 'box',
                                    'size': [FIRE_SIZE, 2.0, FIRE_SIZE], 'agent_types': {'bits': lib.HUMANOID}})])
    b.create([empty('Burning Ground', [0, 0, 0])])
    for index, (x, z) in enumerate(FIRE_PATCHES):
        key = 'Fire %d' % (index + 1)
        b.create([empty(key, [x, 0, z], parent='Burning Ground'),
                  prim(key + ' Flames', 'cube', [0, 0.03, 0], [FIRE_SIZE, 0.04, FIRE_SIZE], material='Fire',
                       parent=key)])
        b.components([(key, 'Nav Area')])
        b.props([(key, 'Nav Area', {'mode': 'mark_volume', 'area': {'index': lib.AREAS['Fire']}, 'shape': 'box',
                                    'size': [FIRE_SIZE, 2.0, FIRE_SIZE], 'agent_types': {'bits': lib.HUMANOID}})])
    b.components([('Burning Ground', 'Script', NS + 'BurningGround')])
    b.props([('Burning Ground', 'Script', NS + 'BurningGround', {'burning': 2, 'period': 4.0})])
    # Saved switched off, so the baked mesh leaves them out: in play the script lights them in turn, and the
    # polygons under a lit patch take the Fire area without a rebuild.
    lib.call('scene_set_active_batch', {'items': [{'entity_id': b.id('Fire %d' % (index + 1)), 'active': False}
                                                  for index in range(len(FIRE_PATCHES))]})


def build_doors(b):
    """Doors that are Nav Obstacles, each slid by a lever: open, a door waits inside its wall."""
    for key, x, middle, (lever_x, lever_z) in DOORS:
        # Open, the door stands inside the wall beside its doorway; shut, it slides along the wall into it.
        b.create([empty(key, [x, 0, middle - DOORWAY - 0.5]),
                  prim(key + ' Panel', 'cube', [0, DOOR_HEIGHT * 0.5, 0], [0.4, DOOR_HEIGHT, DOORWAY],
                       material='Wood', parent=key)])
        b.components([(key, 'Nav Obstacle')])
        b.props([(key, 'Nav Obstacle', {'shape': 'box', 'center': [0, WALL_HEIGHT * 0.5, 0],
                                        'size': [0.4, WALL_HEIGHT, DOORWAY], 'carve_when_still': True,
                                        'still_time': 0.5})])
        lever = key + ' Lever'
        lib.solid(b, lever, [lever_x, 0.5, lever_z], [0.5, 1.0, 0.5], 'Steel Dark')
        b.create([prim(lever + ' Handle', 'cube', [0, 0.7, 0], [0.12, 0.9, 0.12], [35, 0, 0], material='Paint Red',
                       parent=lever)])
        b.components([(lever, 'Script', NS + 'Lever')])
        b.props([(lever, 'Script', NS + 'Lever', {'door': '@' + key, 'handle': '@' + lever + ' Handle',
                                                 'slide': [0.0, 0.0, DOORWAY + 0.5], 'slideTime': 0.8})])
        lib.floating_label(b, lever + ' Label', [lever_x, 2.2, lever_z], 'Lever: shuts the door.', None,
                           cap_height=0.3, area=(10, 1.2), color=(1, 0.85, 0.5, 1))


def build_horde(b):
    b.create([empty('Horde', [0, 0, 0])])
    lib.character(b, 'Monster', [0, -100, 0], 'Monster', radius=0.35, height=1.4, parent='Horde')
    # One model a monster: the nose the template got is not drawn by the instanced mode, so it goes.
    nose = b.id('Monster Nose')
    lib.call('scene_delete_entities_batch', {'entity_ids': [nose]})
    b.create([prim('Strike Ring', 'cylinder', [0, -100, 0], [12.0, 0.04, 12.0], material='Dot Yellow', parent='Horde')])
    b.create([empty('Camp ' + name, list(at), parent='Horde') for name, at in CAMPS.items()])
    b.components([('Horde', 'Script', NS + 'Horde')])
    b.props([('Horde', 'Script', NS + 'Horde', {'template': '@Monster', 'strikeRing': '@Strike Ring',
                                               'perCamp': 50, 'campRadius': 4.0})])


def build_labels(b):
    base = [-14.0, 2.0, Z[1] - 10.0]
    lib.floating_label(b, 'Crypt Label', stacked(base, 2.4), 'THE CRYPT', None, cap_height=0.7, area=(10, 1.2))
    lib.floating_label(b, 'Crypt Detail', base,
                       'Ten packs of fifty wait in the rooms and on the balcony. They wake when you come near, chase '
                       'you and gather round you. Space strikes the monsters round you; M switches how they are made '
                       'and drawn.', None, cap_height=0.34, area=(12, 2.6), color=(0.9, 0.92, 0.95, 1))


def build_volume(b):
    b.create([empty('Crypt Volume', [0.0, 5.0, (Z[0] + Z[1]) * 0.5])])
    b.components([('Crypt Volume', 'Nav Mesh Volume')])
    # Half a metre inside its tiles on every side: it covers the Crypt's tiles and none of the playground's.
    b.props([('Crypt Volume', 'Nav Mesh Volume', {
        'size': [X[1] - X[0] - 1.0, 14.0, Z[1] - Z[0] - 1.0], 'agent_types': {'bits': lib.HUMANOID},
        'geometry': 'colliders', 'bake': 'in_editor', 'runtime_updates': 'obstacles', 'detail': 'standard'})])


def build_scene():
    # A scene loaded beside the playground brings no camera, sky or post-processing of its own.
    lib.call('scene_new_from_preset', {'preset': 'low', 'force': True})
    for name in ('Volume Global', 'Reflection Probe  Global', 'Sky & Directional Light', 'Main Camera'):
        lib.delete_named(name)
    b = lib.Builder('Crypt')
    build_ground(b)
    build_walls(b)
    build_hall(b)
    build_fire(b)
    build_doors(b)
    build_horde(b)
    build_labels(b)
    build_volume(b)
    lib.call('scene_save', {'key': CRYPT})
    print('crypt built')


def build_gate():
    lib.call('scene_open', {'key': PLAYGROUND})
    camera = lib.camera_id()
    # The station turns to face the Crypt: its local +Z points south.
    b = lib.Builder('Station - Crypt', (0, 0, -58), 180)
    b.ids['Station'] = b.root
    h = 4.0
    b.create([empty('Crypt Gate Viewpoint', [0, 0, -5.0])])
    lib.solid(b, 'Gate Pillar West', [-4.0, h * 0.5, 0], [1.0, h, 1.0], 'Stone Dark')
    lib.solid(b, 'Gate Pillar East', [4.0, h * 0.5, 0], [1.0, h, 1.0], 'Stone Dark')
    b.create([prim('Gate Lintel', 'cube', [0, h + 0.3, 0], [9.0, 0.6, 1.0], material='Paint Red')])
    lib.floating_label(b, 'Sign', [0, h + 2.4, -0.8], '9. CRYPT', camera, cap_height=0.55, area=(10, 1.0))
    lib.floating_label(b, 'Gate State', [0, h + 1.3, 0.0], '', camera, cap_height=0.32, area=(11, 1.2),
                       color=(0.9, 0.92, 0.95, 1))
    home = lib.find('Home')[0]
    b.components([('Station', 'Script', NS + 'Station'), ('Station', 'Script', NS + 'FarGate')])
    b.props([
        ('Station', 'Script', NS + 'Station', {
            'order': 9, 'title': 'Crypt',
            'description': 'An action role-playing slice: ten packs of fifty monsters in rooms round a great hall. '
                           'A pack wakes when you come near, chases you round doors, over burning ground and down '
                           'from the balcony, and gathers round you.',
            'tryText': 'Walk in and wake a pack, then strike with Space. Press M to switch how the monsters are made '
                       'and drawn, and compare the times on the card. Pull a lever to shut a door on a pack.',
            'viewpoint': '@Crypt Gate Viewpoint', 'radius': 12.0}),
        ('Station', 'Script', NS + 'FarGate', {
            'farField': CRYPT_ASSET, 'placeName': 'Crypt', 'loadRadius': 14.0, 'home': home, 'unloadRadius': 16.0,
            'label': '@Gate State'}),
    ])
    welcome = lib.find('Welcome Detail')[0]
    lib.call('scene_set_component_properties_batch', {'items': [
        {'entity_id': welcome, 'component': 'Text', 'properties': {'text': lib.WELCOME_DETAIL}}]})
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
