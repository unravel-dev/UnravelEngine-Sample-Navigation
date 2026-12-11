"""Builder helpers for the navigation sample: a thin layer over the editor's MCP tools.

Every station builder makes its entities under one root, so running it again deletes the root and builds the station
from scratch. Calls batch where the tools batch; ids come back in item order.
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import mcp  # noqa: E402

MAT = 'app:/data/Materials/'
NS = 'NavigationSample.'


def call(tool, args):
    """Calls a tool; raises with its message when it fails. Returns parsed JSON (or text)."""
    text, _, is_error = mcp.call(tool, args)
    if is_error:
        raise RuntimeError('%s failed: %s' % (tool, text[:2000]))
    try:
        result = json.loads(text)
    except ValueError:
        return text
    if isinstance(result, dict) and result.get('warnings'):
        print('  warning from %s: %s' % (tool, result['warnings']))
    return result


def find(name, parent=None):
    args = {'name_exact': name}
    if parent:
        args['parent_id'] = parent
    return [e['id'] for e in call('scene_find_entities', args)['entities']]


def delete_named(name):
    ids = find(name)
    if ids:
        call('scene_delete_entities_batch', {'entity_ids': ids})


def yaw_quat_rotate(yaw_degrees, v):
    """Turns a vector about +Y (the engine's yaw)."""
    a = math.radians(yaw_degrees)
    c, s = math.cos(a), math.sin(a)
    return [v[0] * c + v[2] * s, v[1], -v[0] * s + v[2] * c]


class Builder:
    """Collects entities to create, then components, properties and parents, and sends them in batches."""

    def __init__(self, root_name, position=(0, 0, 0), yaw=0.0):
        delete_named(root_name)
        self.origin = list(position)
        self.yaw = yaw
        self.root = call('scene_create_batch', {'items': [
            {'kind': 'empty', 'name': root_name, 'position': list(position), 'rotation_euler': [0, yaw, 0]}]})['created'][0]['id']
        self.ids = {}

    # --- placement -------------------------------------------------------------------------------------------------

    def world(self, local):
        """A point in the station's space (meters, turned with the station) in the world."""
        turned = yaw_quat_rotate(self.yaw, local)
        return [self.origin[i] + turned[i] for i in range(3)]

    # --- entities --------------------------------------------------------------------------------------------------

    def create(self, items):
        """
        Creates entities, a call per level of parenting. Items take 'key' (a name to find the id by later) and
        'parent' (a key, also one made in the same call).
        """
        pending = list(items)
        while pending:
            ready = [item for item in pending if not item.get('parent') or item['parent'] in self.ids]
            if not ready:
                raise RuntimeError('unknown parents: %s' % sorted({item['parent'] for item in pending}))
            payload = []
            for item in ready:
                entry = {k: v for k, v in item.items() if k not in ('key', 'parent')}
                parent = item.get('parent')
                entry['parent_id'] = self.ids[parent] if parent else self.root
                entry.setdefault('space', 'local')
                payload.append(entry)
            created = call('scene_create_batch', {'items': payload})['created']
            for item, made in zip(ready, created):
                self.ids[item.get('key') or item.get('name')] = made['id']
            pending = [item for item in pending if item not in ready]
        return [self.ids[item.get('key') or item.get('name')] for item in items]

    def id(self, key):
        return self.ids[key]

    def components(self, items):
        """[(key, component, type_name or None)]: adds them in one call."""
        payload = []
        for key, component, *rest in items:
            entry = {'entity_id': self.ids[key], 'component': component}
            if rest and rest[0]:
                entry['type_name'] = rest[0]
            payload.append(entry)
        if payload:
            call('scene_add_components_batch', {'items': payload})

    def props(self, items):
        """[(key, component, properties) or (key, 'Script', type_name, properties)]: sets them in one call."""
        payload = []
        for item in items:
            if len(item) == 4:
                key, component, type_name, properties = item
                payload.append({'entity_id': self.ids[key], 'component': component, 'type_name': type_name,
                                'properties': self.resolve(properties)})
            else:
                key, component, properties = item
                payload.append({'entity_id': self.ids[key], 'component': component, 'properties': self.resolve(properties)})
        if payload:
            call('scene_set_component_properties_batch', {'items': payload})

    def resolve(self, value):
        """Replaces '@key' strings with entity ids, recursively."""
        if isinstance(value, str) and value.startswith('@'):
            return self.ids[value[1:]]
        if isinstance(value, list):
            return [self.resolve(v) for v in value]
        if isinstance(value, dict):
            return {k: self.resolve(v) for k, v in value.items()}
        return value

    def materials(self, items):
        """[(key, material, index)]"""
        payload = [{'entity_id': self.ids[key], 'material': material, 'index': index} for key, material, index in items]
        if payload:
            call('scene_set_model_materials_batch', {'items': payload})


# --- item makers: dictionaries for Builder.create ---------------------------------------------------------------------

# The cylinder primitive is 1 m across and 2 m tall; prim takes the height a cylinder should have.
CYLINDER_MESH_HEIGHT = 2.0
# A physics cylinder for a scaled cylinder primitive: the shape scales with the entity like the mesh does.
CYLINDER = {'type': 'cylinder', 'radius': 0.5, 'length': CYLINDER_MESH_HEIGHT}


def prim(key, primitive, position, scale=(1, 1, 1), rotation=(0, 0, 0), material=None, parent=None, name=None):
    """A primitive; scale is its size in meters (a cylinder's Y is its height)."""
    scale = list(scale)
    if primitive == 'cylinder':
        scale[1] /= CYLINDER_MESH_HEIGHT
    item = {'kind': 'primitive', 'key': key, 'name': name or key, 'primitive': primitive, 'position': list(position),
            'scale': scale, 'rotation_euler': list(rotation)}
    if material:
        item['material'] = MAT + material + '.mat'
    if parent:
        item['parent'] = parent
    return item


def empty(key, position, rotation=(0, 0, 0), parent=None, name=None, scale=(1, 1, 1)):
    item = {'kind': 'empty', 'key': key, 'name': name or key, 'position': list(position), 'rotation_euler': list(rotation),
            'scale': list(scale)}
    if parent:
        item['parent'] = parent
    return item


# Text renders font_size glyphs about 0.06 m tall (cap height) per unit at scale 1. Labels keep one glyph size, so they
# rasterize equally crisp, and scale the entity to the cap height they want.
TEXT_FONT_SIZE = 48
CAP_PER_FONT_UNIT = 0.06


def text_scale(cap_height):
    return cap_height / (CAP_PER_FONT_UNIT * TEXT_FONT_SIZE)


def text_item(key, position, rotation=(0, 0, 0), parent=None, name=None, cap_height=0.2):
    s = text_scale(cap_height)
    item = {'kind': 'text', 'key': key, 'name': name or key, 'position': list(position), 'rotation_euler': list(rotation),
            'scale': [s, s, s]}
    if parent:
        item['parent'] = parent
    return item


def light_item(key, light_type, position, rotation=(0, 0, 0), parent=None, name=None):
    item = {'kind': 'light', 'key': key, 'name': name or key, 'light_type': light_type, 'position': list(position),
            'rotation_euler': list(rotation)}
    if parent:
        item['parent'] = parent
    return item


def mesh(key, asset, position, rotation=(0, 0, 0), scale=(1, 1, 1), parent=None, name=None):
    item = {'kind': 'mesh', 'key': key, 'name': name or key, 'asset': asset, 'position': list(position),
            'rotation_euler': list(rotation), 'scale': list(scale)}
    if parent:
        item['parent'] = parent
    return item


# --- property makers --------------------------------------------------------------------------------------------------

def static_box(**extra):
    return dict({'body_type': 'static', 'shapes': [{'type': 'box'}]}, **extra)


def text_props(text, cap_height=0.2, area=(4, 1), color=(1, 1, 1, 1), align='center', outline=True):
    """Text in a wrap box of area meters, with glyphs cap_height meters tall (the entity's scale must match)."""
    s = text_scale(cap_height)
    props = {'text': text, 'font_size': TEXT_FONT_SIZE, 'auto_size': False, 'area': [area[0] / s, area[1] / s],
             'is_rich': False,
             'alignment': {'horizontal': align, 'vertical': 'middle'}, 'overflow': 'word'}
    style = {'text_color': list(color)}
    if outline:
        style['outline_color'] = [0, 0, 0, 0.85]
        style['outline_width'] = 0.12
    props['style'] = style
    return props




# --- navigation -------------------------------------------------------------------------------------------------------

# The project's areas, by the order of its Navigation settings.
AREAS = {'Walkable': 0, 'Not Walkable': 1, 'Jump': 2, 'Road': 3, 'Mud': 4, 'Water': 5, 'Fire': 6, 'Paving': 7}
# The project's agent types, as bits of an agent type mask.
HUMANOID = 1
GIANT = 2
ALL_AGENTS = HUMANOID | GIANT


def nav_area(b, key, position, size, area, parent=None, shape='box', agent_types=ALL_AGENTS):
    """An empty with a Nav Area that marks the ground inside a box (or an upright cylinder) as an area."""
    b.create([empty(key, position, parent=parent)])
    b.components([(key, 'Nav Area')])
    b.props([(key, 'Nav Area', {'mode': 'mark_volume', 'area': {'index': AREAS[area]}, 'shape': shape,
                                'size': list(size), 'agent_types': {'bits': agent_types}})])
    return key


def solid(b, key, position, size, material, parent=None, rotation=(0, 0, 0)):
    """A box the mesh is built around: a cube with a static collider."""
    b.create([prim(key, 'cube', position, size, rotation, material=material, parent=parent)])
    b.components([(key, 'Physics')])
    b.props([(key, 'Physics', static_box())])
    return key


def flat(b, key, position, size, material, parent=None):
    """A thin painted patch on the ground, with no collider: it only shows an area."""
    b.create([prim(key, 'cube', [position[0], 0.03, position[2]], [size[0], 0.02, size[1]], material=material,
                   parent=parent)])
    return key


def floating_label(b, key, position, text, camera, cap_height=0.28, area=(6, 1.2), color=(1, 1, 1, 1), target=None,
                   height=2.4, parent=None):
    """
    A label that faces the camera; with a target it floats over that entity. With no camera it faces the Follow
    Camera, for a scene loaded beside the playground.
    """
    label(b, key, position, text, cap_height=cap_height, area=area, color=color, dynamic=True, parent=parent)
    b.components([(key, 'Script', NS + 'FloatingLabel')])
    props = {'height': height}
    if camera is not None:
        props['viewCamera'] = camera
    if target:
        props['target'] = '@' + target
    b.props([(key, 'Script', NS + 'FloatingLabel', props)])
    return key


def label(b, key, position, text, cap_height=0.1, area=(3, 1.0), rotation=(0, 0, 0), color=(1, 1, 1, 1), parent=None,
          dynamic=False, align='center'):
    """A world-space label; dynamic for text a script rewrites."""
    b.create([text_item(key, position, rotation, parent=parent, cap_height=cap_height)])
    props = text_props(text, cap_height=cap_height, area=area, color=color, align=align)
    if dynamic:
        props['buffer_type'] = 'dynamic_buffer'
    b.props([(key, 'Text', props)])
    return key


def path_dots(b, key, material, parent=None):
    """A Path Dots entity with its dot template, under the ground until play copies it."""
    b.create([empty(key, [0, 0, 0], parent=parent),
              prim(key + ' Dot', 'cylinder', [0, -100, 0], [0.22, 0.04, 0.22], material=material, parent=key)])
    b.components([(key, 'Script', NS + 'PathDots')])
    b.props([(key, 'Script', NS + 'PathDots', {'template': '@' + key + ' Dot'})])
    return key


def character(b, key, position, material, radius=0.4, height=1.8, parent=None):
    """A capsule body with a nose that shows where it faces; its pivot is at its feet."""
    b.create([
        empty(key, position, parent=parent),
        prim(key + ' Body', 'capsule_2m', [0, height * 0.5, 0], [radius * 2, height * 0.5, radius * 2], material=material,
             parent=key),
        prim(key + ' Nose', 'cube', [0, height * 0.78, radius * 0.9], [radius * 0.5, radius * 0.3, radius * 0.6],
             material='Paint Black', parent=key),
    ])
    return key


# --- stations ---------------------------------------------------------------------------------------------------------

# What the plaza's welcome sign says under its title.
WELCOME_DETAIL = ('Click the ground to walk there. Seven stations around this plaza and gates to the Far Field and the '
                  'Crypt show what the navigation of Unravel Engine can do; keys 1 - 9 go to them.')

RING_RADIUS = 38.0
STATION_PAD = 24.0
STATION_COUNT = 7


def station_angle(order):
    """The angle on the ring of the station numbered order, from 1: the stations stand evenly round it."""
    return (order - 1) * 360.0 / STATION_COUNT


def ring_position(angle_degrees, radius=RING_RADIUS):
    a = math.radians(angle_degrees)
    return [radius * math.sin(a), 0.0, radius * math.cos(a)]


def camera_id():
    ids = find('Main Camera')
    if not ids:
        raise RuntimeError('the scene has no Main Camera: run world.py first')
    return ids[0]


def station(name, order, title, description, try_text, accent):
    """
    A station root on the ring around the plaza: its local +Z points away from the plaza. Adds the Station script, a
    pad with an accent edge, its title floating over the way in and the viewpoint its number key puts the hero at.
    """
    angle = station_angle(order)
    position = ring_position(angle)
    b = Builder('Station - ' + name, position, angle)
    b.ids['Station'] = b.root
    half = STATION_PAD * 0.5
    camera = camera_id()
    b.create([
        prim('Pad', 'cube', [0, -0.48, 0], [STATION_PAD, 1.0, STATION_PAD], material='Pad'),
        prim('Pad Edge', 'cube', [0, 0.03, -half + 0.2], [STATION_PAD, 0.04, 0.4], material=accent),
        empty('Viewpoint', [0, 0, -half + 5.0]),
    ])
    b.components([('Station', 'Script', NS + 'Station'), ('Pad', 'Physics')])
    b.props([
        ('Station', 'Script', NS + 'Station', {'order': order, 'title': title, 'description': description,
                                               'tryText': try_text, 'viewpoint': '@Viewpoint', 'radius': half + 3.0}),
        ('Pad', 'Physics', static_box()),
    ])
    floating_label(b, 'Sign', [0, 3.2, -half + 0.4], '%d. %s' % (order, title.upper()), camera, cap_height=0.55,
                   area=(14, 1.0), color=(1, 1, 1, 1))
    return b, camera
