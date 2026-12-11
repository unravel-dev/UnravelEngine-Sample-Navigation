"""Creates (or updates) the sample's materials.

    python build/materials.py
"""
import lib

TEX = 'app:/data/Textures/'

# name: properties
MATERIALS = {
    'Floor Grid': {'color_map': TEX + 'floor_grid_albedo.png', 'normal_map': TEX + 'floor_grid_normal.png',
                   'roughness_map': TEX + 'floor_grid_roughness.png', 'base_color': [0.6, 0.66, 0.62, 1],
                   'roughness': 1, 'tiling': [70, 70]},
    'Plaza': {'color_map': TEX + 'floor_grid_albedo.png', 'normal_map': TEX + 'floor_grid_normal.png',
              'roughness_map': TEX + 'floor_grid_roughness.png', 'base_color': [0.55, 0.57, 0.62, 1], 'roughness': 1,
              'tiling': [8, 8]},
    'Pad': {'color_map': TEX + 'floor_grid_albedo.png', 'normal_map': TEX + 'floor_grid_normal.png',
            'base_color': [0.42, 0.45, 0.5, 1], 'roughness': 0.9, 'tiling': [12, 12]},
    'Stone': {'base_color': [0.58, 0.56, 0.52, 1], 'roughness': 0.85},
    'Stone Dark': {'base_color': [0.3, 0.3, 0.32, 1], 'roughness': 0.8},
    'Crate': {'base_color': [0.62, 0.45, 0.28, 1], 'roughness': 0.8},
    'Road': {'base_color': [0.78, 0.72, 0.56, 1], 'roughness': 0.9},
    'Mud': {'base_color': [0.32, 0.22, 0.12, 1], 'roughness': 0.6},
    'Water': {'base_color': [0.1, 0.5, 0.65, 1], 'roughness': 0.05},
    'Paving': {'base_color': [0.26, 0.3, 0.4, 1], 'roughness': 0.8},
    'Fire': {'base_color': [1, 0.35, 0.08, 1], 'emissive_color': [1, 0.32, 0.05, 1], 'emissive_intensity': 6},
    'Dot Hero': {'base_color': [0.3, 0.85, 1, 1], 'emissive_color': [0.3, 0.85, 1, 1], 'emissive_intensity': 4},
    'Dot Yellow': {'base_color': [1, 0.8, 0.2, 1], 'emissive_color': [1, 0.8, 0.2, 1], 'emissive_intensity': 3},
    'Dot Green': {'base_color': [0.3, 1, 0.45, 1], 'emissive_color': [0.3, 1, 0.45, 1], 'emissive_intensity': 3},
    'Dot Pink': {'base_color': [1, 0.4, 0.8, 1], 'emissive_color': [1, 0.4, 0.8, 1], 'emissive_intensity': 3},
    'Dot White': {'base_color': [0.9, 0.92, 0.95, 1], 'emissive_color': [0.9, 0.92, 0.95, 1], 'emissive_intensity': 2},
    'Lamp Green': {'base_color': [0.2, 1, 0.4, 1], 'emissive_color': [0.2, 1, 0.4, 1], 'emissive_intensity': 6},
    'Lamp Red': {'base_color': [1, 0.15, 0.1, 1], 'emissive_color': [1, 0.12, 0.08, 1], 'emissive_intensity': 6},
    'Beam Green': {'base_color': [0.2, 1, 0.4, 1], 'emissive_color': [0.2, 1, 0.4, 1], 'emissive_intensity': 12},
    'Beam Red': {'base_color': [1, 0.15, 0.1, 1], 'emissive_color': [1, 0.12, 0.08, 1], 'emissive_intensity': 12},
    'Marker': {'base_color': [0.3, 0.85, 1, 1], 'emissive_color': [0.3, 0.85, 1, 1], 'emissive_intensity': 3},
    'Hero': {'base_color': [0.15, 0.55, 0.95, 1], 'roughness': 0.4},
    'Paint Orange': {'base_color': [0.95, 0.45, 0.1, 1], 'roughness': 0.5},
    'Paint Yellow': {'base_color': [0.95, 0.78, 0.15, 1], 'roughness': 0.5},
    'Paint Green': {'base_color': [0.2, 0.62, 0.3, 1], 'roughness': 0.5},
    'Paint Teal': {'base_color': [0.1, 0.6, 0.62, 1], 'roughness': 0.5},
    'Paint Blue': {'base_color': [0.15, 0.38, 0.82, 1], 'roughness': 0.5},
    'Paint Purple': {'base_color': [0.5, 0.25, 0.78, 1], 'roughness': 0.5},
    'Paint Pink': {'base_color': [0.9, 0.35, 0.65, 1], 'roughness': 0.5},
    'Paint Red': {'base_color': [0.78, 0.16, 0.12, 1], 'roughness': 0.5},
    'Paint White': {'base_color': [0.9, 0.9, 0.9, 1], 'roughness': 0.55},
    'Paint Black': {'base_color': [0.05, 0.05, 0.06, 1], 'roughness': 0.6},
    'Steel Dark': {'base_color': [0.18, 0.19, 0.21, 1], 'metallic': 1, 'roughness': 0.45},
    'Wood': {'base_color': [0.55, 0.38, 0.22, 1], 'roughness': 0.85},
    'Cloth Red': {'base_color': [0.7, 0.15, 0.12, 1], 'roughness': 0.9},
    'Cloth Blue': {'base_color': [0.15, 0.3, 0.7, 1], 'roughness': 0.9},
    'Cloth Green': {'base_color': [0.2, 0.55, 0.25, 1], 'roughness': 0.9},
    'Crypt Floor': {'color_map': TEX + 'floor_grid_albedo.png', 'normal_map': TEX + 'floor_grid_normal.png',
                    'roughness_map': TEX + 'floor_grid_roughness.png', 'base_color': [0.36, 0.33, 0.32, 1],
                    'roughness': 1, 'tiling': [66, 66]},
    'Monster': {'base_color': [0.55, 0.08, 0.1, 1], 'emissive_color': [1, 0.15, 0.1, 1], 'emissive_intensity': 0.6,
                'roughness': 0.5},
}


def existing(keys):
    found = lib.call('assets_get_batch', {'items': [{'key': key} for key in keys]})
    return {item['location'] for item in found.get('results', []) if item.get('ok')}


def ensure(kind, folder, ext, table):
    keys = ['app:/data/%s/%s%s' % (folder, name, ext) for name in table]
    have = set()
    try:
        have = existing(keys)
    except RuntimeError:
        pass
    create = [{'type': kind, 'folder': 'app:/data/' + folder, 'name': name, 'properties': props}
              for (name, props), key in zip(table.items(), keys) if key not in have]
    if create:
        result = lib.call('assets_create_batch', {'items': create})
        print('created', len(create), kind, str(result)[:300])
    update = [{'asset': key, 'properties': props} for (name, props), key in zip(table.items(), keys) if key in have]
    if update:
        lib.call('assets_set_properties_batch', {'items': update})
        print('updated', len(update), kind)


if __name__ == '__main__':
    try:
        lib.call('assets_create_folder', {'path': 'Materials'})
    except RuntimeError as error:
        print('folder Materials', str(error)[:120])
    ensure('material', 'Materials', '.mat', MATERIALS)
