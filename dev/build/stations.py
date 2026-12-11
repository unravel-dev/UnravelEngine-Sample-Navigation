"""The seven stations around the plaza; the gate to the Far Field, station 8, is built by farfield.py.

    python build/stations.py            rebuild every station
    python build/stations.py 2 5        rebuild stations 2 and 5
"""
import sys

import lib
from lib import NS, empty, prim


def walker(b, camera, key, position, material, dots_material, point_a, point_b, radius=0.4, height=1.8, speed=3.5,
           agent_type='', keep_off='', costs='', repath=0.0, caption=None):
    """A FilterWalker with its own path dots and a label floating over it."""
    lib.character(b, key, position, material, radius=radius, height=height)
    lib.path_dots(b, key + ' Dots', dots_material)
    lib.floating_label(b, key + ' Label', [position[0], height + 0.6, position[2]], caption or key, camera,
                       cap_height=0.34, area=(7, 1.4), target=key, height=height + 0.7)
    b.components([(key, 'Script', NS + 'FilterWalker')])
    b.props([(key, 'Script', NS + 'FilterWalker', {
        'pointA': '@' + point_a, 'pointB': '@' + point_b, 'agentType': agent_type, 'keepOff': keep_off,
        'costs': costs, 'speed': speed, 'repathInterval': repath, 'pathDots': '@' + key + ' Dots',
        'label': '@' + key + ' Label'})])


def post(b, key, position, material='Paint White'):
    """A short marker post the walkers walk between; it has no collider, so the mesh runs under it."""
    b.create([
        empty(key, position),
        prim(key + ' Mark', 'cylinder', [0, 0.02, 0], [0.9, 0.04, 0.9], material=material, parent=key),
    ])
    return key


# --- 1. Areas and Costs -----------------------------------------------------------------------------------------------

def build_areas():
    b, camera = lib.station(
        'Areas', 1, 'Areas and Costs',
        'A pond of Water, a band of Mud and a Road around the field. Each walker searches with its own filter: the '
        'project\'s costs, Water that costs no more than grass, and a Road that costs 0.3 a meter.',
        'Watch the three ways they take between the same two posts. Click the pond and the mud: the HUD names the '
        'ground clicked and the cost of the path.', 'Paint Teal')
    # The pond in the middle, mud to its right, a road loop on the left.
    lib.flat(b, 'Pond', [0, 0, 0], [6, 6], 'Water')
    lib.nav_area(b, 'Pond Area', [0, 0, 0], [6, 2, 6], 'Water')
    lib.flat(b, 'Mud Band', [6.75, 0, 0], [7.5, 3], 'Mud')
    lib.nav_area(b, 'Mud Area', [6.75, 0, 0], [7.5, 2, 3], 'Mud')
    for key, position, size in (('Road West', [-8.5, 0, 0], [2, 18.6]),
                                ('Road South', [-4.25, 0, -8.6], [10.5, 1.4]),
                                ('Road North', [-4.25, 0, 8.6], [10.5, 1.4])):
        lib.flat(b, key, position, size, 'Road')
        lib.nav_area(b, key + ' Area', position, [size[0], 2, size[1]], 'Road')
    post(b, 'Post South', [0, 0, -8.6])
    post(b, 'Post North', [0, 0, 8.6])
    walker(b, camera, 'Walker', [-0.9, 0, -8.6], 'Paint White', 'Dot White', 'Post South', 'Post North',
           caption='Walker')
    walker(b, camera, 'Wader', [0, 0, -8.6], 'Paint Teal', 'Dot Green', 'Post South', 'Post North', costs='Water=1')
    walker(b, camera, 'Courier', [0.9, 0, -8.6], 'Paint Yellow', 'Dot Yellow', 'Post South', 'Post North',
           costs='Road=0.3')


# --- 2. Islands and Reach ---------------------------------------------------------------------------------------------

def build_islands():
    b, camera = lib.station(
        'Islands', 2, 'Islands and Reach',
        'The plateau has no way up: its top is an island of its own, so nothing on the ground reaches it. The walled '
        'garden has one gateway, which a lever shuts with a sliding door: a Nav Obstacle that is cut out of the mesh '
        'once it stands still.',
        'Click the plateau. Click the lever to shut the door, and watch the garden lamp turn red when the tiles under '
        'the door are built again without the gateway.', 'Paint Purple')
    lib.solid(b, 'Plateau', [-6, 1.5, 3], [7, 3, 7], 'Stone')
    # The garden: four walls with a gateway in the south one.
    wall_height = 1.4
    lib.solid(b, 'Garden West', [2.2, wall_height * 0.5, 4.5], [0.4, wall_height, 9], 'Stone Dark')
    lib.solid(b, 'Garden East', [10.8, wall_height * 0.5, 4.5], [0.4, wall_height, 9], 'Stone Dark')
    lib.solid(b, 'Garden North', [6.5, wall_height * 0.5, 9], [9, wall_height, 0.4], 'Stone Dark')
    lib.solid(b, 'Garden South West', [3.5, wall_height * 0.5, 0], [3, wall_height, 0.4], 'Stone Dark')
    lib.solid(b, 'Garden South East', [9.5, wall_height * 0.5, 0], [3, wall_height, 0.4], 'Stone Dark')
    # The gateway is paved.
    lib.flat(b, 'Gateway', [6.5, 0, 0], [3, 1.2], 'Paving')
    lib.nav_area(b, 'Gateway Area', [6.5, 0, 0], [3, 2, 1.2], 'Paving')
    # The door waits outside the garden, in front of the west part of the wall, and slides east to shut the gateway.
    # It has no collider: the volume builds from colliders, and the door is in the mesh only as a carved obstacle.
    b.create([empty('Door', [3.5, 0, -0.45]),
              prim('Door Panel', 'cube', [0, 0.6, 0], [3, 1.2, 0.3], material='Paint Red', parent='Door')])
    b.components([('Door', 'Nav Obstacle')])
    b.props([('Door', 'Nav Obstacle', {'shape': 'box', 'center': [0, 0.6, 0], 'size': [3, 1.2, 0.3],
                                       'carve_when_still': True, 'still_time': 0.5})])
    # The lever: a post with a handle; a click on either walks the hero there to pull it.
    lib.solid(b, 'Lever', [6.5, 0.5, -3.5], [0.5, 1.0, 0.5], 'Steel Dark')
    b.create([prim('Lever Handle', 'cube', [0, 0.7, 0], [0.12, 0.9, 0.12], [35, 0, 0], material='Paint Red',
                   parent='Lever')])
    b.components([('Lever', 'Script', NS + 'Lever')])
    b.props([('Lever', 'Script', NS + 'Lever', {'door': '@Door', 'handle': '@Lever Handle', 'slide': [3.0, 0.0, 0.45],
                                                'slideTime': 0.8})])
    lib.floating_label(b, 'Lever Label', [6.5, 2.2, -3.5], 'Lever: opens and closes the gateway.', camera,
                       cap_height=0.3, area=(6, 1.4), color=(1, 0.85, 0.5, 1))
    # Lamps that ask whether they can be walked to from the post.
    post(b, 'Reach Post', [0, 0, -8], 'Paint Purple')
    for key, position, name in (('Yard Lamp', [-4, 0, -4], 'Yard'),
                                ('Garden Lamp', [6.5, 0, 5], 'Garden'),
                                ('Plateau Lamp', [-6, 3, 3], 'Plateau')):
        b.create([prim(key + ' Post', 'cylinder', [position[0], position[1] + 0.6, position[2]], [0.12, 1.2, 0.12],
                       material='Steel Dark'),
                  prim(key, 'sphere', [position[0], position[1] + 1.35, position[2]], [0.5, 0.5, 0.5],
                       material='Lamp Green')])
        lib.floating_label(b, key + ' Label', [position[0], position[1] + 2.4, position[2]], name, camera,
                           cap_height=0.3, area=(7, 2.0))
        b.components([(key, 'Script', NS + 'ReachLamp')])
        b.props([(key, 'Script', NS + 'ReachLamp', {
            'from': '@Reach Post', 'reachable': lib.MAT + 'Lamp Green.mat', 'unreachable': lib.MAT + 'Lamp Red.mat',
            'label': '@' + key + ' Label', 'lampName': name})])


# --- 3. Agent Types ---------------------------------------------------------------------------------------------------

def build_agent_types():
    b, camera = lib.station(
        'Agent Types', 3, 'Agent Types',
        'Each agent type has a mesh of its own, built for its size. The door in the wall is 1.6 m wide: the Humanoid '
        'walks through it, and the Giant, 2.2 m across, goes round by the wide gate.',
        'In the editor, the Scene view\'s Navigation menu shows either type\'s mesh: the Giant\'s keeps further from '
        'the walls and has no way through the door.', 'Paint Orange')
    height = 2.6
    # A wall across the pad with a narrow door and a wide gate.
    for key, x0, x1 in (('Wall West', -12, -4.8), ('Wall Middle', -3.2, 4.8), ('Wall East', 9.2, 12)):
        lib.solid(b, key, [(x0 + x1) * 0.5, height * 0.5, 0], [x1 - x0, height, 0.6], 'Stone')
    b.create([prim('Door Lintel', 'cube', [-4, height - 0.25, 0], [1.6, 0.5, 0.6], material='Stone Dark')])
    post(b, 'Post South', [-4, 0, -7], 'Paint Orange')
    post(b, 'Post North', [-4, 0, 7], 'Paint Orange')
    walker(b, camera, 'Humanoid', [-4.8, 0, -7], 'Paint Blue', 'Dot Hero', 'Post South', 'Post North',
           agent_type='Humanoid')
    walker(b, camera, 'Giant', [-2.6, 0, -7], 'Paint Orange', 'Dot Yellow', 'Post South', 'Post North',
           radius=1.1, height=3.2, speed=2.6, agent_type='Giant')


# --- 4. Moving Areas --------------------------------------------------------------------------------------------------

def build_moving_areas():
    b, camera = lib.station(
        'Moving Areas', 4, 'Moving Areas',
        'Burning ground slides across a paved field. Its Nav Area (Fire, cost 20) moves in play: the polygons it '
        'covers take its area, with no tile rebuilt, and walkers that search again four times a second turn aside.',
        'The paving is a checkerboard of two areas, so its polygons are small and the fire marks only the ground it '
        'is on. Turn on the Navigation overlay in the Scene view to see them change.', 'Paint Red')
    # A checkerboard of Paving cells over the walkable field: small polygons the fire takes whole.
    cell = 2.0
    for ix in range(-4, 4):
        for iz in range(-4, 4):
            if (ix + iz) % 2 == 0:
                x = (ix + 0.5) * cell
                z = (iz + 0.5) * cell
                lib.nav_area(b, 'Paving %d %d' % (ix, iz), [x, 0, z], [cell, 2, cell], 'Paving')
    lib.flat(b, 'Paving Field', [0, 0, 0], [16, 16], 'Paving')
    b.create([empty('Fire', [0, 0, 0])])
    b.create([prim('Fire Glow', 'cube', [0, 0.04, 0], [3.6, 0.06, 3.6], material='Fire', parent='Fire')])
    b.components([('Fire', 'Nav Area'), ('Fire', 'Script', NS + 'SlidingArea')])
    b.props([('Fire', 'Nav Area', {'mode': 'mark_volume', 'area': {'index': lib.AREAS['Fire']}, 'shape': 'box',
                                   'size': [3.6, 2, 3.6], 'agent_types': {'bits': lib.ALL_AGENTS}}),
             ('Fire', 'Script', NS + 'SlidingArea', {'range': 5.0, 'period': 14.0})])
    for index, x in enumerate((-4.5, 0.0, 4.5)):
        a = post(b, 'Post South %d' % (index + 1), [x, 0, -10], 'Paint Red')
        z = post(b, 'Post North %d' % (index + 1), [x, 0, 10], 'Paint Red')
        walker(b, camera, 'Runner %d' % (index + 1), [x, 0, -10], 'Paint White', 'Dot Pink', a, z, speed=3.0,
               repath=0.25)


# --- 5. Queries -------------------------------------------------------------------------------------------------------

def build_queries():
    b, camera = lib.station(
        'Queries', 5, 'Queries',
        'Wanderers pick points with RandomPoint. The sentry walks a straight line to you over the mesh with Raycast, '
        'and the scout runs for the nearest wall with FindNearestEdge when you come close.',
        'Walk behind a crate and watch the sentry\'s beam stop at its edge. Walk up to the scout.', 'Paint Green')
    for index, (x, z, sx, sz) in enumerate(((-3, 2, 2, 2), (2, -2, 3, 1.4), (4, 4, 1.4, 3), (-6, -5, 2, 2),
                                            (0, 7, 4, 1.2))):
        lib.solid(b, 'Crate %d' % (index + 1), [x, 0.6, z], [sx, 1.2, sz], 'Crate')
    lib.solid(b, 'Low Wall', [-8, 0.6, 4], [0.5, 1.2, 8], 'Stone')
    b.create([empty('Wander Home', [0, 0, 0])])
    for index, (x, z) in enumerate(((-2, -6), (5, 0), (-6, 1))):
        key = 'Wanderer %d' % (index + 1)
        lib.character(b, key, [x, 0, z], 'Paint Green')
        lib.path_dots(b, key + ' Dots', 'Dot Green')
        b.components([(key, 'Script', NS + 'Wanderer')])
        b.props([(key, 'Script', NS + 'Wanderer', {'home': '@Wander Home', 'radius': 9.0,
                                                    'pathDots': '@' + key + ' Dots'})])
    # The sentry: a short tower with its beam.
    # The raycast starts at its eye, on the ground in front of the tower: a point inside the tower is off the mesh.
    lib.solid(b, 'Sentry Tower', [8, 0.75, 8], [1.2, 1.5, 1.2], 'Steel Dark')
    b.create([empty('Sentry', [8, 0, 6.6]),
              prim('Sentry Eye', 'sphere', [0, 1.6, 1.4], [0.35, 0.35, 0.35], material='Beam Green', parent='Sentry'),
              prim('Sentry Beam', 'cube', [0, -100, 0], [0.08, 0.08, 1], material='Beam Green')])
    lib.floating_label(b, 'Sentry Label', [8, 2.6, 8], 'Sentry', camera, cap_height=0.32, area=(8, 1.4))
    b.components([('Sentry', 'Script', NS + 'Sentry')])
    b.props([('Sentry', 'Script', NS + 'Sentry', {'beam': '@Sentry Beam', 'clear': lib.MAT + 'Beam Green.mat',
                                                  'blocked': lib.MAT + 'Beam Red.mat',
                                                  'label': '@Sentry Label'})])
    # The scout.
    lib.character(b, 'Scout', [-4, 0, -1], 'Paint Yellow')
    lib.path_dots(b, 'Scout Dots', 'Dot Yellow')
    lib.floating_label(b, 'Scout Label', [-4, 2.4, -1], 'Scout', camera, cap_height=0.32, area=(8, 1.4),
                       target='Scout')
    b.components([('Scout', 'Script', NS + 'CoverSeeker')])
    b.props([('Scout', 'Script', NS + 'CoverSeeker', {'pathDots': '@Scout Dots', 'label': '@Scout Label'})])


# --- 6. Async Paths ---------------------------------------------------------------------------------------------------

def build_async():
    b, camera = lib.station(
        'Async', 6, 'Paths in the Background',
        'A market crowd asks for every path with FindPathAsync and waits without holding up the frame. The engine '
        'answers the waiting requests together, several on worker threads at once.',
        'The label counts the answers each second. Click among the stalls: your own path is found at once with '
        'FindPath.', 'Paint Blue')
    for index, (x, z, material) in enumerate(((-6, -4, 'Cloth Red'), (-6, 1, 'Cloth Blue'), (-6, 6, 'Cloth Green'),
                                              (6, -4, 'Cloth Green'), (6, 1, 'Cloth Red'), (6, 6, 'Cloth Blue'),
                                              (0, 9, 'Cloth Red'))):
        key = 'Stall %d' % (index + 1)
        lib.solid(b, key, [x, 0.5, z], [3, 1.0, 1.8], 'Wood')
        b.create([prim(key + ' Awning', 'cube', [x, 2.2, z], [3.4, 0.08, 2.2], material=material)])
    b.create([empty('Market', [0, 0, 1])])
    lib.character(b, 'Villager', [0, -100, 0], 'Paint Pink', radius=0.3, height=1.5)
    lib.floating_label(b, 'Market Label', [0, 3.2, -6], 'Market', camera, cap_height=0.36, area=(13, 1.2))
    b.components([('Market', 'Script', NS + 'AsyncMarket')])
    b.props([('Market', 'Script', NS + 'AsyncMarket', {'villager': '@Villager', 'count': 24, 'radius': 9.0,
                                                       'label': '@Market Label'})])

# --- 7. Links ---------------------------------------------------------------------------------------------------------

def nav_link(b, key, start, end, traversal, two_way=True, width=0.0, parent=None):
    """An empty at a link's start with a Nav Link to its end; both in the station's space."""
    b.create([empty(key, start, parent=parent)])
    b.components([(key, 'Nav Link')])
    b.props([(key, 'Nav Link', {'start': [0, 0, 0], 'end': [end[i] - start[i] for i in range(3)], 'width': width,
                                'two_way': two_way, 'traversal': traversal})])
    return key


def porter(b, camera, key, position, material, point_a, point_b, lift):
    """A Nav Agent that carries loads between two posts; its label names the link it crosses."""
    lib.character(b, key, position, material, radius=0.35, height=1.7)
    lib.floating_label(b, key + ' Label', [position[0], lift, position[2]], key, camera, cap_height=0.26,
                       area=(6, 1.0), target=key, height=lift)
    b.components([(key, 'Nav Agent'), (key, 'Script', NS + 'Porter')])
    b.props([(key, 'Nav Agent', {'radius': 0.35, 'speed': 3.0, 'stop_distance': 0.2}),
             (key, 'Script', NS + 'Porter', {'pointA': '@' + point_a, 'pointB': '@' + point_b,
                                             'label': '@' + key + ' Label'})])


def build_links():
    b, camera = lib.station(
        'Links', 7, 'Links',
        'Two terraces 1.6 m high with a 2 m gap. A ladder climbs the west one and a pad teleports onto the east one. '
        "The jump across the gap is a Nav Link: the gap is wider than the Humanoid's Max Jump, so Generate Links "
        'leaves it out, but it makes the drops down every edge.',
        'Click a terrace and watch the path go up the ladder. Pull the lever to turn the jump off: the porters go '
        'round by the ladder, the drops and the teleporter.', 'Paint Pink')
    top = 1.6
    lib.solid(b, 'Terrace West', [-5, top * 0.5, 5], [10, top, 8], 'Stone')
    lib.solid(b, 'Terrace East', [6, top * 0.5, 5], [8, top, 8], 'Stone')
    # The ladder up the west terrace's south face.
    b.create([empty('Ladder', [-6, 0, 0.95])])
    for side in (-0.35, 0.35):
        b.create([prim('Ladder Rail %+.0f' % (side * 10), 'cube', [side, top * 0.5 + 0.1, 0], [0.08, top + 0.2, 0.08],
                       material='Wood', parent='Ladder')])
    for index in range(4):
        b.create([prim('Ladder Rung %d' % (index + 1), 'cube', [0, 0.3 + index * 0.4, 0], [0.7, 0.06, 0.06],
                       material='Wood', parent='Ladder')])
    nav_link(b, 'Ladder Link', [-6, 0, 0.3], [-6, top, 1.7], 'climb')
    # The jump across the gap, with a mark at each end.
    nav_link(b, 'Jump Link', [-0.7, top, 6.5], [2.7, top, 6.5], 'jump')
    for key, x in (('Jump Mark West', -0.7), ('Jump Mark East', 2.7)):
        b.create([prim(key, 'cylinder', [x, top + 0.02, 6.5], [0.8, 0.03, 0.8], material='Paint Pink')])
    lib.floating_label(b, 'Jump Label', [1, top + 2.0, 6.5], 'Jump', camera, cap_height=0.3, area=(5, 1.0),
                       color=(1, 0.85, 0.5, 1))
    # The teleporter: a pad on the ground that sends agents onto the east terrace, one way.
    b.create([prim('Teleport Pad', 'cylinder', [9, 0.02, -2], [1.2, 0.04, 1.2], material='Paint Purple'),
              prim('Teleport Arrival', 'cylinder', [8.5, top + 0.02, 8], [1.2, 0.04, 1.2], material='Paint Purple')])
    nav_link(b, 'Teleport Link', [9, 0, -2], [8.5, top, 8], 'teleport', two_way=False)
    # The lever turns the jump off, and on again.
    lib.solid(b, 'Lever', [1, 0.5, -4], [0.5, 1.0, 0.5], 'Steel Dark')
    b.create([prim('Lever Handle', 'cube', [0, 0.7, 0], [0.12, 0.9, 0.12], [35, 0, 0], material='Paint Red',
                   parent='Lever')])
    b.components([('Lever', 'Script', NS + 'Lever')])
    b.props([('Lever', 'Script', NS + 'Lever', {'link': '@Jump Link', 'handle': '@Lever Handle'})])
    lib.floating_label(b, 'Lever Label', [1, 2.2, -4], 'Lever: turns the jump off and on.', camera, cap_height=0.3,
                       area=(6, 1.4), color=(1, 0.85, 0.5, 1))
    # Porters between the ground and the terraces.
    post(b, 'Post Ground West', [-7, 0, -7], 'Paint Pink')
    post(b, 'Post East Top', [6.5, top, 5], 'Paint Pink')
    post(b, 'Post Ground East', [6, 0, -7], 'Paint Pink')
    post(b, 'Post West Top', [-4, top, 5], 'Paint Pink')
    porter(b, camera, 'Climber', [-7, 0, -6], 'Paint Green', 'Post East Top', 'Post Ground West', 2.3)
    porter(b, camera, 'Hopper', [6, 0, -6], 'Paint Yellow', 'Post West Top', 'Post Ground East', 2.9)


STATIONS = {1: build_areas, 2: build_islands, 3: build_agent_types, 4: build_moving_areas, 5: build_queries,
            6: build_async, 7: build_links}

if __name__ == '__main__':
    numbers = [int(arg) for arg in sys.argv[1:]] or sorted(STATIONS)
    for number in numbers:
        STATIONS[number]()
        print('station', number, 'built')
    lib.call('scene_save', {})
