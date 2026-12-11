"""The agents the crowd walks: a pack that follows the hero, and porters that pass each other in a narrow door.

    python build/agents.py          rebuild the pack and the porters (run world.py and stations.py first)
"""
import lib
from lib import NS, empty, prim

# The camp sits on the plaza's open side, between the paths to stations 5 and 6.
CAMP = lib.ring_position((lib.station_angle(5) + lib.station_angle(6)) * 0.5, 15.0)


def build_pack(camera):
    b = lib.Builder('Pack', CAMP, 0)
    b.ids['Pack'] = b.root
    b.create([
        prim('Camp Mark', 'cylinder', [0, 0.012, 0], [10, 0.02, 10], material='Pad'),
    ])
    lib.character(b, 'Follower', [0, -100, 0], 'Paint Green', radius=0.35, height=1.4)
    lib.floating_label(b, 'Pack Label', [0, 2.6, 0], 'Pack', camera, cap_height=0.32, area=(12, 1.2))
    b.components([('Pack', 'Script', NS + 'Pack')])
    b.props([('Pack', 'Script', NS + 'Pack', {'template': '@Follower', 'count': 60, 'campRadius': 4.5,
                                             'speed': 5.0, 'label': '@Pack Label'})])


def build_porters(camera):
    """Two porters at station 3 that start on opposite sides of the 1.6 m door and meet in it."""
    station = lib.find('Station - Agent Types')
    if not station:
        raise RuntimeError('station 3 is missing: run stations.py 3 first')
    b = lib.Builder('Porters', lib.ring_position(lib.station_angle(3)), lib.station_angle(3))
    for key, z in (('Porter Post South', -10.0), ('Porter Post North', 10.0)):
        b.create([empty(key, [-4.0, 0, z]),
                  prim(key + ' Mark', 'cylinder', [0, 0.02, 0], [0.9, 0.04, 0.9], material='Paint Green', parent=key)])
    # Their labels float at two heights, so they stay apart while the porters pass.
    for key, z, first, second, material, lift in (('Porter West', -9.0, 'North', 'South', 'Paint Green', 2.3),
                                                  ('Porter East', 9.0, 'South', 'North', 'Paint Yellow', 2.9)):
        lib.character(b, key, [-4.0, 0, z], material, radius=0.35, height=1.7)
        lib.floating_label(b, key + ' Label', [-4.0, lift, z], key, camera, cap_height=0.26, area=(6, 1.0),
                           target=key, height=lift)
        b.components([(key, 'Nav Agent'), (key, 'Script', NS + 'Porter')])
        b.props([(key, 'Nav Agent', {'radius': 0.35, 'speed': 3.0, 'stop_distance': 0.2}),
                 (key, 'Script', NS + 'Porter', {'pointA': '@Porter Post ' + first, 'pointB': '@Porter Post ' + second,
                                                 'label': '@' + key + ' Label'})])


if __name__ == '__main__':
    camera = lib.camera_id()
    build_pack(camera)
    build_porters(camera)
    lib.call('scene_save', {})
    print('agents built')
