"""The playground's frame: the ground, the plaza, the hero and its camera, the HUD and the Nav Mesh Volume.

    python build/world.py new     start the scene over from the showcase preset (the open scene must be saved)
    python build/world.py         rebuild the frame in the open scene
"""
import sys

import lib
from lib import NS, empty, prim

SCENE = 'Scenes/Playground'
# The volume covers the ground and the plaza's tower roof, for both agent types.
VOLUME_SIZE = [124, 14, 124]


def new_scene():
    lib.call('scene_new_from_preset', {'preset': 'showcase', 'force': True})
    lib.call('scene_save', {'key': SCENE})


def build_ground():
    b = lib.Builder('Ground')
    b.create([prim('Floor', 'cube', [0, -0.5, 0], [140, 1, 140], material='Floor Grid')])
    b.components([('Floor', 'Physics')])
    b.props([('Floor', 'Physics', lib.static_box())])


def build_plaza(camera):
    """The plaza the hero starts on: pillars to walk around and a tower whose roof is an island of its own."""
    b = lib.Builder('Plaza')
    b.create([
        prim('Plaza Floor', 'cylinder', [0, 0.01, 0], [20, 0.02, 20], material='Plaza'),
        empty('Home', [0, 0, -4]),
    ])
    for index, (x, z) in enumerate(((-5, 3), (-3, 6), (3, -6.5), (-6.5, -3))):
        lib.solid(b, 'Pillar %d' % (index + 1), [x, 1.5, z], [1.2, 3, 1.2], 'Stone')
    lib.solid(b, 'Tower', [7, 4, -1.5], [3.5, 8, 3.5], 'Stone Dark')
    lib.floating_label(b, 'Tower Label', [7, 9.4, -1.5],
                       'Click the tower\'s roof: it is an island of its own, so the path ends at its foot.', camera,
                       cap_height=0.32, area=(8, 2.0), color=(1, 0.85, 0.5, 1))
    lib.floating_label(b, 'Welcome', [0, 3.6, 8.5], 'NAVIGATION PLAYGROUND', camera, cap_height=0.8, area=(16, 1.4))
    lib.floating_label(b, 'Welcome Detail', [0, 2.6, 8.5], lib.WELCOME_DETAIL, camera, cap_height=0.32, area=(13, 1.6),
                       color=(0.9, 0.92, 0.95, 1))
    # Paths from the plaza to each station.
    paths = []
    for index in range(lib.STATION_COUNT):
        angle = lib.station_angle(index + 1)
        length = lib.RING_RADIUS - 10.0 - lib.STATION_PAD * 0.5
        middle = lib.ring_position(angle, 10.0 + length * 0.5)
        paths.append(prim('Path %d' % (index + 1), 'cube', [middle[0], 0.008, middle[2]], [3.2, 0.016, length + 0.5],
                          [0, angle, 0], material='Plaza'))
    b.create(paths)


def build_hero(camera):
    lib.delete_named('Hero')
    lib.delete_named('Hero Path')
    b = lib.Builder('Hero', (0, 0, -4), 0)
    b.ids['Hero'] = b.root
    b.create([
        prim('Hero Body', 'capsule_2m', [0, 0.9, 0], [0.8, 0.9, 0.8], material='Hero', parent='Hero'),
        prim('Hero Nose', 'cube', [0, 1.4, 0.36], [0.2, 0.12, 0.25], material='Paint Black', parent='Hero'),
    ])
    path = lib.Builder('Hero Path')
    lib.path_dots(path, 'Hero Dots', 'Dot Hero')
    path.create([prim('Target Marker', 'cylinder', [0, -100, 0], [0.9, 0.03, 0.9], material='Marker')])
    b.components([('Hero', 'Nav Agent'), ('Hero', 'Script', NS + 'Hero')])
    # The highest priority: the crowd gives way to the hero, and nobody pushes it.
    b.props([('Hero', 'Nav Agent', {'speed': 6.0, 'acceleration': 40.0, 'turn_speed': 900.0, 'stop_distance': 0.15,
                                    'priority': 'highest', 'can_be_pushed': False}),
             ('Hero', 'Script', NS + 'Hero', {'viewCamera': camera, 'pathDots': path.id('Hero Dots'),
                                              'targetMarker': path.id('Target Marker')})])
    return b.root


def build_camera(camera, hero):
    lib.call('scene_set_transforms_batch', {'items': [{'entity_id': camera, 'position': [0, 18, -18],
                                                       'rotation_euler': [52, 0, 0]}]})
    scripts = lib.call('scene_get_entities_batch', {'entity_ids': [camera], 'detail': 'components'})
    if not any(s['type'] == NS + 'FollowCamera' for s in scripts['entities'][0].get('scripts', [])):
        lib.call('scene_add_components_batch', {'items': [
            {'entity_id': camera, 'component': 'Script', 'type_name': NS + 'FollowCamera'}]})
    lib.call('scene_set_component_properties_batch', {'items': [
        {'entity_id': camera, 'component': 'Camera', 'properties': {'camera': {'field_of_view': 50, 'far_clip': 400}}},
        {'entity_id': camera, 'component': 'Script', 'type_name': NS + 'FollowCamera', 'properties': {'target': hero}},
    ]})


def build_hud():
    lib.delete_named('HUD')
    hud = lib.call('scene_create_batch', {'items': [{'kind': 'ui_document', 'name': 'HUD'}]})['created'][0]['id']
    lib.call('scene_add_components_batch', {'items': [
        {'entity_id': hud, 'component': 'Script', 'type_name': NS + 'Hud'}]})
    home = lib.find('Home')[0]
    lib.call('scene_set_component_properties_batch', {'items': [
        {'entity_id': hud, 'component': 'UI Document', 'properties': {'asset': 'app:/data/UI/Hud.rhtml'}},
        {'entity_id': hud, 'component': 'Script', 'type_name': NS + 'Hud', 'properties': {
            'document': hud, 'home': home}},
    ]})
    return hud


def build_volume():
    lib.delete_named('Nav Mesh Volume')
    volume = lib.call('scene_create_batch', {'items': [
        {'kind': 'nav_mesh_volume', 'name': 'Nav Mesh Volume', 'position': [0, 5, 0]}]})['created'][0]['id']
    lib.call('scene_set_component_properties_batch', {'items': [
        {'entity_id': volume, 'component': 'Nav Mesh Volume', 'properties': {
            'size': VOLUME_SIZE, 'agent_types': {'bits': lib.ALL_AGENTS}, 'geometry': 'colliders',
            'bake': 'in_editor', 'runtime_updates': 'obstacles', 'detail': 'standard'}}]})
    return volume


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'new':
        new_scene()
    camera = lib.camera_id()
    build_ground()
    build_plaza(camera)
    hero = build_hero(camera)
    build_camera(camera, hero)
    build_hud()
    build_volume()
    lib.call('scene_save', {})
    print('world built')
