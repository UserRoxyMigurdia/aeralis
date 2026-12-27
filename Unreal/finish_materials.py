"""Import open-source CC0 PBR textures, compile 8 Master Materials, and upgrade
all district MaterialInstanceConstants for painterly PBR + wind + water + cloth.
"""
import unreal as u
from pathlib import Path
import traceback, time, os

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent
PBR_DIR = REPO / 'public' / 'world' / 'pbr'
LOG = ROOT / 'materials.log'
if not globals().get('AERALIS_LIBRARY'):
    LOG.write_text('', encoding='utf8')

def report(*args):
    with LOG.open('a', encoding='utf8') as fp:
        print(*args, file=fp)

MEL = u.MaterialEditingLibrary
EAL = u.EditorAssetLibrary
AT = u.AssetToolsHelpers.get_asset_tools()
NANO = u.MaterialUsage.MATUSAGE_NANITE

# Linear tints matching the Blender look & concept-art palette.
TINTS = {
    'sod0': (.55, 1.38, .58), 'sod1': (.82, 1.42, .56), 'sod2': (1.22, 1.50, .62),
    'sod3': (1.55, 1.28, .58), 'sod4': (.50, .98, .58), 'sod5': (.70, 1.06, .66),
    'oak': (.72, .56, .42), 'bark': (.97, .83, .62), 'grey': (.64, .72, .80),
    'rim': (1.32, 1.28, 1.16), 'chalk': (1.26, 1.32, 1.36), 'path': (1.28, 1.18, 1.04),
    'loam': (1.42, 1.22, .96), 'ochre': (.94, .61, .34), 'blue': (.41, .54, .70),
    'sea': (.64, 1.01, .89), 'copper': (.56, 1.28, .82), 'night': (.28, .39, .59),
    'leaf0': (.51, .77, .58), 'leaf1': (.63, .92, .51), 'leaf2': (.85, .96, .71),
    'leaf3': (1.04, 1.14, .78), 'wheat': (1.20, 1.18, .92), 'flowers': (1.08, 1.12, .94),
    'stand': (.61, .83, .68), 'wine': (.44, .042, .048),
}

# Exact palette used in Blender/foliage.py (linear RGB) so Unreal matches Cycles.
FOL_PALETTES = [
    [(.024, .068, .026), (.068, .165, .042), (.160, .305, .064), (.355, .495, .125)],
    [(.020, .062, .032), (.054, .145, .048), (.128, .268, .072), (.285, .435, .118)],
    [(.032, .066, .024), (.090, .168, .038), (.195, .295, .066), (.405, .475, .142)],
    [(.026, .074, .022), (.078, .182, .036), (.185, .340, .058), (.425, .545, .138)],
]
for _p, _tones in enumerate(FOL_PALETTES):
    for _t, _c in enumerate(_tones):
        TINTS[f'fol{_p}{_t}'] = _c


def save_asset(asset):
    if asset is None:
        return
    for i in range(6):
        if EAL.save_loaded_asset(asset, False):
            return
        time.sleep(0.4 + i * 0.15)
    raise RuntimeError(f'Save failed: {asset.get_path_name()}')


def import_pbr_textures():
    tex_map = {}
    files = sorted(p for p in PBR_DIR.iterdir() if p.suffix.lower() in ('.jpg', '.png'))
    if not files:
        raise RuntimeError(f'No PBR textures in {PBR_DIR}. Run node tools/fetch_pbr.mjs first.')
    dest = '/Game/Textures/PBR'
    for f in files:
        name = f.stem
        pkg = f'{dest}/{name}'
        existing = EAL.load_asset(pkg) if EAL.does_asset_exist(pkg) else None
        if isinstance(existing, u.Texture2D):
            tex_map[name] = existing
            continue
        task = u.AssetImportTask()
        task.filename = str(f)
        task.destination_path = dest
        task.destination_name = name
        task.automated = True
        task.replace_existing = True
        task.save = False
        AT.import_asset_tasks([task])
        tex = EAL.load_asset(pkg)
        if not isinstance(tex, u.Texture2D):
            raise RuntimeError(f'Failed to import texture {f}')
        low = name.lower()
        if 'nor_dx' in low or 'normaldx' in low:
            tex.set_editor_property('srgb', False)
            tex.set_editor_property('compression_settings', u.TextureCompressionSettings.TC_NORMALMAP)
            tex.set_editor_property('flip_green_channel', False)
        elif any(k in low for k in ('_arm_', 'roughness', 'ambientocclusion')):
            tex.set_editor_property('srgb', False)
            tex.set_editor_property('compression_settings', u.TextureCompressionSettings.TC_DEFAULT)
        else:
            tex.set_editor_property('srgb', True)
            tex.set_editor_property('compression_settings', u.TextureCompressionSettings.TC_DEFAULT)
        save_asset(tex)
        tex_map[name] = tex
    report('IMPORTED_PBR', len(tex_map), sorted(tex_map.keys()))
    return tex_map


def create_master(name, pkg_dir='/Game/Materials'):
    path = f'{pkg_dir}/{name}'
    if EAL.does_asset_exist(path):
        m = EAL.load_asset(path)
        MEL.delete_all_material_expressions(m)
    else:
        m = AT.create_asset(name, pkg_dir, u.Material, u.MaterialFactoryNew())
    return m


# Small graph builder helpers
def expr(m, cls, x, y, **props):
    n = MEL.create_material_expression(m, cls, x, y)
    for k, v in props.items():
        n.set_editor_property(k, v)
    return n

def conn(a, a_out, b, b_in):
    MEL.connect_material_expressions(a, a_out, b, b_in)

def out_prop(node, output_name, prop):
    MEL.connect_material_property(node, output_name, prop)

def const(m, val, x, y):
    return expr(m, u.MaterialExpressionConstant, x, y, r=float(val))

def const3(m, rgb, x, y):
    return expr(m, u.MaterialExpressionConstant3Vector, x, y, constant=u.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))

def vec_param(m, name, rgba, x, y):
    return expr(m, u.MaterialExpressionVectorParameter, x, y,
                parameter_name=name, default_value=u.LinearColor(rgba[0], rgba[1], rgba[2], rgba[3]))

def scalar_param(m, name, val, x, y):
    return expr(m, u.MaterialExpressionScalarParameter, x, y,
                parameter_name=name, default_value=float(val))

def tex_param(m, name, tex, sampler_type, x, y):
    return expr(m, u.MaterialExpressionTextureSampleParameter2D, x, y,
                parameter_name=name, texture=tex, sampler_type=sampler_type)

def mask(m, src, src_out, x, y, r=False, g=False, b=False, a=False):
    n = expr(m, u.MaterialExpressionComponentMask, x, y, r=r, g=g, b=b, a=a)
    conn(src, src_out, n, '')
    return n

def mul(m, a, ao, b, bo, x, y):
    n = expr(m, u.MaterialExpressionMultiply, x, y)
    conn(a, ao, n, 'A')
    conn(b, bo, n, 'B')
    return n

def add(m, a, ao, b, bo, x, y):
    n = expr(m, u.MaterialExpressionAdd, x, y)
    conn(a, ao, n, 'A')
    conn(b, bo, n, 'B')
    return n

def sub(m, a, ao, b, bo, x, y):
    n = expr(m, u.MaterialExpressionSubtract, x, y)
    conn(a, ao, n, 'A')
    conn(b, bo, n, 'B')
    return n

def lerp(m, a, ao, b, bo, alpha, alo, x, y):
    n = expr(m, u.MaterialExpressionLinearInterpolate, x, y)
    conn(a, ao, n, 'A')
    conn(b, bo, n, 'B')
    conn(alpha, alo, n, 'Alpha')
    return n

def sin_node(m, src, src_out, x, y):
    n = expr(m, u.MaterialExpressionSine, x, y)
    conn(src, src_out, n, '')
    return n

def cos_node(m, src, src_out, x, y):
    n = expr(m, u.MaterialExpressionCosine, x, y)
    conn(src, src_out, n, '')
    return n

def clamp01(m, src, src_out, x, y):
    n = expr(m, u.MaterialExpressionSaturate, x, y)
    conn(src, src_out, n, '')
    return n

def power(m, base, bo, exp_val, x, y):
    e = const(m, exp_val, x - 160, y + 60)
    n = expr(m, u.MaterialExpressionPower, x, y)
    conn(base, bo, n, 'Base')
    conn(e, '', n, 'Exponent')
    return n

def one_minus(m, src, src_out, x, y):
    n = expr(m, u.MaterialExpressionOneMinus, x, y)
    conn(src, src_out, n, '')
    return n

def append2(m, a, ao, b, bo, x, y):
    n = expr(m, u.MaterialExpressionAppendVector, x, y)
    conn(a, ao, n, 'A')
    conn(b, bo, n, 'B')
    return n

def normalize(m, src, src_out, x, y):
    n = expr(m, u.MaterialExpressionNormalize, x, y)
    conn(src, src_out, n, '')
    return n

def scale_normal(m, norm_node, strength_node, x, y, src_out='RGB'):
    """Flatten or boost tangent-space normal XY while preserving Z."""
    xy = mask(m, norm_node, src_out, x, y, r=True, g=True)
    z = mask(m, norm_node, src_out, x, y + 80, b=True)
    xy_s = mul(m, xy, '', strength_node, '', x + 160, y)
    v = append2(m, xy_s, '', z, '', x + 320, y + 20)
    return normalize(m, v, '', x + 480, y + 20)

def finish_master(m):
    MEL.recompile_material(m)
    errs = list(MEL.get_material_error_expressions(m))
    if errs:
        raise RuntimeError(f'Material {m.get_name()} compile errors: {[str(x) for x in errs]}')
    save_asset(m)
    report('MASTER_OK', m.get_name())
    return m


def build_grass_master(tex):
    m = create_master('M_AeralisGrass')
    m.set_editor_property('shading_model', u.MaterialShadingModel.MSM_DEFAULT_LIT)
    m.set_editor_property('blend_mode', u.BlendMode.BLEND_OPAQUE)
    m.set_editor_property('used_with_nanite', True)

    wp = expr(m, u.MaterialExpressionWorldPosition, -1800, 0)
    wxy = mask(m, wp, '', -1600, 0, r=True, g=True)

    close_tile = scalar_param(m, 'CloseTiling', 1.0 / 480.0, -1600, -160)
    macro_tile = scalar_param(m, 'MacroTiling', 1.0 / 5680.0, -1600, 140)
    uv_close = mul(m, wxy, '', close_tile, '', -1380, -80)
    uv_macro = mul(m, wxy, '', macro_tile, '', -1380, 120)

    # Sample actual meadow patterns on two unrelated scales. Warp the rock UVs
    # with the first sample to break up long rows, including at far mip levels.
    cover = tex_param(m, 'MeadowCover', tex['aerial_grass_rock_diff_1k'], u.MaterialSamplerType.SAMPLERTYPE_COLOR, -1880, 650)
    conn(mul(m, wxy, '', const(m, 1/63800., -2200, 680), '', -2040, 610), '', cover, 'Coordinates')
    warp = mask(m, cover, 'RGB', -1570, 800, r=True, g=True)
    uv_macro = add(m, uv_macro, '', mul(m, warp, '', const(m, .63, -1510, 940), '', -1370, 800), '', -1190, 80)
    patches = tex_param(m, 'MeadowPatches', tex['Grass004_1K-JPG_Color'], u.MaterialSamplerType.SAMPLERTYPE_COLOR, -1340, 1480)
    conn(mul(m, uv_macro, '', const(m, .321, -1660, 1450), '', -1510, 1290), '', patches, 'Coordinates')
    mottling = add(m, mul(m, cover, 'G', const(m, 1.9, -1160, 1300), '', -960, 1260), '',
                   mul(m, patches, 'R', const(m, 1.2, -1130, 1600), '', -960, 1410), '', -790, 1300)
    blend_mask = clamp01(m, add(m, mottling, '', const(m, .13, -750, 1420), '', -610, 1240), '', -440, 1230)

    t_close_c = tex_param(m, 'CloseColor', tex['Grass004_1K-JPG_Color'], u.MaterialSamplerType.SAMPLERTYPE_COLOR, -1100, -480)
    t_close_n = tex_param(m, 'CloseNormal', tex['Grass004_1K-JPG_NormalDX'], u.MaterialSamplerType.SAMPLERTYPE_NORMAL, -1100, -240)
    t_close_r = tex_param(m, 'CloseRough', tex['Grass004_1K-JPG_Roughness'], u.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR, -1100, 0)

    t_macro_c = tex_param(m, 'MacroColor', tex['aerial_grass_rock_diff_1k'], u.MaterialSamplerType.SAMPLERTYPE_COLOR, -1100, 260)
    t_macro_n = tex_param(m, 'MacroNormal', tex['aerial_grass_rock_nor_dx_1k'], u.MaterialSamplerType.SAMPLERTYPE_NORMAL, -1100, 720)
    t_macro_arm = tex_param(m, 'MacroARM', tex['aerial_grass_rock_arm_1k'], u.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR, -1100, 960)

    for node in (t_close_c, t_close_n, t_close_r):
        conn(uv_close, '', node, 'Coordinates')
    for node in (t_macro_c, t_macro_n, t_macro_arm):
        conn(uv_macro, '', node, 'Coordinates')

    base_tint = vec_param(m, 'BaseColorFactor', (0.75, 1.35, 0.56, 1.0), -620, -480)
    mix_col = lerp(m, t_close_c, 'RGB', t_macro_c, 'RGB', blend_mask, '', -620, -220)
    # Soft sunlit luminance variation so vast hills never look flat.
    lum_var = add(m, const(m, 0.90, -620, -40), '', mul(m, blend_mask, '', const(m, 0.20, -620, 40), '', -460, 0), '', -300, -20)
    tinted = mul(m, mix_col, '', base_tint, '', -340, -260)
    out_col = mul(m, tinted, '', lum_var, '', -140, -220)
    out_prop(out_col, '', u.MaterialProperty.MP_BASE_COLOR)

    n_strength = scalar_param(m, 'NormalStrength', 0.85, -460, 720)
    mix_n = lerp(m, t_close_n, 'RGB', t_macro_n, 'RGB', blend_mask, '', -620, 720)
    out_n = scale_normal(m, mix_n, n_strength, -380, 720, src_out='')
    out_prop(out_n, '', u.MaterialProperty.MP_NORMAL)

    # Roughness clamped comfortably in 0.62–0.92 for soft meadow lighting.
    # Reading G gives Roughness for both Poly Haven ARM (R=AO,G=Rough) and ambientCG grayscale Roughness (R=G=B).
    mix_r = lerp(m, t_close_r, 'G', t_macro_arm, 'G', blend_mask, '', -620, 980)
    r_scaled = add(m, const(m, 0.62, -460, 1080), '', mul(m, mix_r, '', const(m, 0.30, -460, 1160), '', -300, 1080), '', -140, 1020)
    out_prop(r_scaled, '', u.MaterialProperty.MP_ROUGHNESS)
    out_prop(t_macro_arm, 'R', u.MaterialProperty.MP_AMBIENT_OCCLUSION)

    return finish_master(m)


def build_pbr_master(tex):
    m = create_master('M_AeralisPBR')
    m.set_editor_property('shading_model', u.MaterialShadingModel.MSM_DEFAULT_LIT)
    m.set_editor_property('blend_mode', u.BlendMode.BLEND_OPAQUE)
    m.set_editor_property('used_with_nanite', True)

    uv = expr(m, u.MaterialExpressionTextureCoordinate, -900, 0)
    t_col = tex_param(m, 'BaseColorTexture', tex['bark_willow_diff_1k'], u.MaterialSamplerType.SAMPLERTYPE_COLOR, -620, -240)
    t_nor = tex_param(m, 'NormalMap', tex['bark_willow_nor_dx_1k'], u.MaterialSamplerType.SAMPLERTYPE_NORMAL, -620, 20)
    t_arm = tex_param(m, 'ARMMap', tex['bark_willow_arm_1k'], u.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR, -620, 280)
    for node in (t_col, t_nor, t_arm):
        conn(uv, '', node, 'Coordinates')

    tint = vec_param(m, 'BaseColorFactor', (1.0, 1.0, 1.0, 1.0), -300, -340)
    out_col = mul(m, t_col, 'RGB', tint, '', -100, -220)
    out_prop(out_col, '', u.MaterialProperty.MP_BASE_COLOR)

    n_strength = scalar_param(m, 'NormalStrength', 1.0, -300, 140)
    out_n = scale_normal(m, t_nor, n_strength, -260, 0)
    out_prop(out_n, '', u.MaterialProperty.MP_NORMAL)

    out_prop(t_arm, 'R', u.MaterialProperty.MP_AMBIENT_OCCLUSION)
    out_prop(t_arm, 'G', u.MaterialProperty.MP_ROUGHNESS)

    return finish_master(m)


def build_foliage_master(tex):
    m = create_master('M_AeralisFoliage')
    m.set_editor_property('shading_model', u.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE)
    m.set_editor_property('two_sided', True)
    m.set_editor_property('blend_mode', u.BlendMode.BLEND_OPAQUE)
    m.set_editor_property('used_with_nanite', True)
    m.set_editor_property('used_with_instanced_static_meshes', True)

    wp = expr(m, u.MaterialExpressionWorldPosition, -1600, 0)
    wxy = mask(m, wp, '', -1400, -140, r=True, g=True)
    uv = mul(m, wxy, '', const(m, 1.0 / 105.0, -1400, -40), '', -1220, -120)

    t_moss_c = tex_param(m, 'MossColor', tex['Moss002_1K-JPG_Color'], u.MaterialSamplerType.SAMPLERTYPE_COLOR, -980, -360)
    t_moss_n = tex_param(m, 'MossNormal', tex['Moss002_1K-JPG_NormalDX'], u.MaterialSamplerType.SAMPLERTYPE_NORMAL, -980, -80)
    t_moss_r = tex_param(m, 'MossRough', tex['Moss002_1K-JPG_Roughness'], u.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR, -980, 180)
    for node in (t_moss_c, t_moss_n, t_moss_r):
        conn(uv, '', node, 'Coordinates')

    tint = vec_param(m, 'BaseColorFactor', (.16, .31, .064, 1.0), -640, -460)
    # 32% Moss002 albedo variation + subtle warm translucency.
    moss_mix = lerp(m, const3(m, (1.0, 1.0, 1.0), -640, -280), '', t_moss_c, 'RGB', const(m, 0.32, -640, -160), '', -420, -300)
    out_col = mul(m, tint, '', moss_mix, '', -200, -340)
    out_prop(out_col, '', u.MaterialProperty.MP_BASE_COLOR)

    sss = mul(m, out_col, '', const3(m, (1.35, 1.45, 0.45), -200, -180), '', 0, -200)
    out_prop(sss, '', u.MaterialProperty.MP_SUBSURFACE_COLOR)

    n_str = scalar_param(m, 'NormalStrength', 0.45, -640, 20)
    out_n = scale_normal(m, t_moss_n, n_str, -480, -60)
    out_prop(out_n, '', u.MaterialProperty.MP_NORMAL)

    # Roughness 0.46–0.80 so sunlit leaf tops catch gentle painterly sheen.
    rough = add(m, const(m, 0.46, -640, 260), '', mul(m, t_moss_r, 'R', const(m, 0.34, -640, 340), '', -460, 240), '', -240, 240)
    out_prop(rough, '', u.MaterialProperty.MP_ROUGHNESS)

    # Two-frequency WPO wind wave: gentle valley gust and smaller local leaf flutter.
    tm = expr(m, u.MaterialExpressionTime, -1600, 480)
    wx = mask(m, wp, '', -1400, 560, r=True)
    wy = mask(m, wp, '', -1400, 660, g=True)
    gust_p = add(m, mul(m, tm, '', const(m, .31, -1400, 460), '', -1200, 480), '',
                 add(m, mul(m, wx, '', const(m, 0.0024, -1400, 740), '', -1200, 580), '',
                     mul(m, wy, '', const(m, 0.0019, -1400, 820), '', -1200, 680), '', -1020, 620), '', -840, 540)
    flut_p = add(m, mul(m, tm, '', const(m, 1.4, -1400, 900), '', -1200, 780), '',
                 add(m, mul(m, wx, '', const(m, 0.021, -1400, 980), '', -1200, 880), '',
                     mul(m, wy, '', const(m, 0.017, -1400, 1060), '', -1200, 980), '', -1020, 920), '', -840, 840)
    sway_x = add(m, mul(m, sin_node(m, gust_p, '', -660, 540), '', const(m, 5.2, -660, 640), '', -480, 560), '',
                 mul(m, sin_node(m, flut_p, '', -660, 840), '', const(m, .92, -660, 940), '', -480, 860), '', -300, 680)
    sway_y = mul(m, cos_node(m, gust_p, '', -660, 700), '', const(m, 2.7, -660, 780), '', -480, 700)
    sway_z = mul(m, sin_node(m, flut_p, '', -660, 1020), '', const(m, .69, -660, 1100), '', -480, 1020)
    wpo = append2(m, append2(m, sway_x, '', sway_y, '', -120, 700), '', sway_z, '', 60, 760)
    out_prop(wpo, '', u.MaterialProperty.MP_WORLD_POSITION_OFFSET)

    return finish_master(m)


def build_crop_master(tex):
    m = create_master('M_AeralisCrop')
    m.set_editor_property('shading_model', u.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE)
    m.set_editor_property('two_sided', True)
    m.set_editor_property('blend_mode', u.BlendMode.BLEND_MASKED)
    m.set_editor_property('opacity_mask_clip_value', 0.38)
    m.set_editor_property('used_with_nanite', True)

    uv = expr(m, u.MaterialExpressionTextureCoordinate, -1400, -100)
    t_col = tex_param(m, 'BaseColorTexture', tex['Grass004_1K-JPG_Color'], u.MaterialSamplerType.SAMPLERTYPE_COLOR, -1100, -260)
    conn(uv, '', t_col, 'Coordinates')

    wp = expr(m, u.MaterialExpressionWorldPosition, -1400, 260)
    wx = mask(m, wp, '', -1200, 260, r=True)
    wy = mask(m, wp, '', -1200, 360, g=True)
    tm = expr(m, u.MaterialExpressionTime, -1400, 460)

    # Rolling sunlit wind-wave brightness across wheat fields.
    gust_p = add(m, mul(m, tm, '', const(m, .47, -1200, 480), '', -1020, 460), '',
                 add(m, mul(m, wx, '', const(m, 0.0042, -1200, 560), '', -1020, 560), '',
                     mul(m, wy, '', const(m, 0.0055, -1200, 640), '', -1020, 660), '', -840, 600), '', -660, 520)
    gust_s = sin_node(m, gust_p, '', -480, 520)
    wave_lum = add(m, const(m, 0.90, -320, 300), '', mul(m, gust_s, '', const(m, 0.14, -320, 380), '', -160, 340), '', -20, 280)

    tint = vec_param(m, 'BaseColorFactor', (1.20, 1.18, 0.92, 1.0), -680, -340)
    base_c = mul(m, t_col, 'RGB', tint, '', -420, -240)
    out_c = mul(m, base_c, '', wave_lum, '', 140, -200)
    out_prop(out_c, '', u.MaterialProperty.MP_BASE_COLOR)
    out_prop(t_col, 'A', u.MaterialProperty.MP_OPACITY_MASK)
    out_prop(mul(m, out_c, '', const3(m, (1.25, 1.15, 0.55), 140, -40), '', 320, -60), '', u.MaterialProperty.MP_SUBSURFACE_COLOR)
    out_prop(const(m, 0.78, 140, 100), '', u.MaterialProperty.MP_ROUGHNESS)

    # Root-locked WPO: UE UV.y=1.0 is ground, UV.y=0.0 is tip -> weight = (1 - UV.y)^2.
    uv_v = mask(m, uv, '', -1100, 780, g=True)
    height_w = power(m, clamp01(m, one_minus(m, uv_v, '', -920, 780), '', -760, 780), '', 2.0, -560, 780)
    flut_p = add(m, mul(m, tm, '', const(m, 3.6, -1200, 920), '', -1020, 900), '',
                 mul(m, wx, '', const(m, 0.032, -1200, 1000), '', -1020, 1000), '', -840, 940)
    sway = add(m, mul(m, gust_s, '', const(m, 14.0, -320, 560), '', -160, 560), '',
               mul(m, sin_node(m, flut_p, '', -660, 940), '', const(m, 4.5, -660, 1020), '', -480, 940), '', 20, 660)
    disp_x = mul(m, sway, '', height_w, '', 200, 720)
    disp_y = mul(m, mul(m, sway, '', const(m, 0.45, 20, 820), '', 200, 840), '', height_w, '', 360, 800)
    wpo = append2(m, append2(m, disp_x, '', disp_y, '', 520, 740), '', const(m, 0.0, 520, 860), '', 680, 760)
    out_prop(wpo, '', u.MaterialProperty.MP_WORLD_POSITION_OFFSET)

    return finish_master(m)


def build_grass_tuft_master(tex):
    m = create_master('M_AeralisGrassTuft')
    m.set_editor_property('shading_model', u.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE)
    m.set_editor_property('two_sided', True)
    m.set_editor_property('blend_mode', u.BlendMode.BLEND_OPAQUE)
    m.set_editor_property('used_with_nanite', True)
    m.set_editor_property('used_with_instanced_static_meshes', True)

    uv = expr(m, u.MaterialExpressionTextureCoordinate, -1400, -100)
    t_col = tex_param(m, 'GrassColor', tex['Grass004_1K-JPG_Color'], u.MaterialSamplerType.SAMPLERTYPE_COLOR, -1100, -280)
    t_nor = tex_param(m, 'GrassNormal', tex['Grass004_1K-JPG_NormalDX'], u.MaterialSamplerType.SAMPLERTYPE_NORMAL, -1100, -20)
    t_rgh = tex_param(m, 'GrassRough', tex['Grass004_1K-JPG_Roughness'], u.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR, -1100, 220)
    for node in (t_col, t_nor, t_rgh):
        conn(uv, '', node, 'Coordinates')

    # Root at UV.y=1 -> tip at UV.y=0.
    uv_v = mask(m, uv, '', -1100, 480, g=True)
    tip_t = clamp01(m, one_minus(m, uv_v, '', -920, 480), '', -760, 480)
    # Use the photo for fine variation. Its darkest soil pixels should not
    # turn thin, double-sided blades into black streaks against the verge.
    grad = lerp(m, const3(m, (.036,.076,.012), -760, -440), '', const3(m, (.36,.49,.084), -760, -340), '', tip_t, '', -520, -380)
    fiber = lerp(m, const(m, .69, -820, -600), '', t_col, 'G', const(m,.32,-800,-510), '', -540, -640)
    out_c = mul(m, fiber, '', grad, '', -260, -300)
    out_prop(out_c, '', u.MaterialProperty.MP_BASE_COLOR)
    transmitted = mul(m, out_c, '', const(m,.29,-140,-590), '', 60,-480)
    out_prop(transmitted, '', u.MaterialProperty.MP_EMISSIVE_COLOR)
    out_prop(mul(m, out_c, '', const3(m, (1.35, 1.45, 0.45), -260, -140), '', -40, -160), '', u.MaterialProperty.MP_SUBSURFACE_COLOR)
    out_prop(scale_normal(m, t_nor, const(m, 0.55, -760, 40), -600, -20), '', u.MaterialProperty.MP_NORMAL)
    out_prop(add(m, const(m, 0.52, -760, 240), '', mul(m, t_rgh, 'R', const(m, 0.30, -760, 320), '', -560, 240), '', -340, 240), '', u.MaterialProperty.MP_ROUGHNESS)

    wp = expr(m, u.MaterialExpressionWorldPosition, -1400, 640)
    wx = mask(m, wp, '', -1200, 640, r=True)
    wy = mask(m, wp, '', -1200, 740, g=True)
    tm = expr(m, u.MaterialExpressionTime, -1400, 840)
    height_w = power(m, tip_t, '', 2.0, -560, 480)
    phase = add(m, mul(m, tm, '', const(m, .47, -1200, 840), '', -1000, 820), '',
                add(m, mul(m, wx, '', const(m, 0.0042, -1200, 920), '', -1000, 920), '',
                    mul(m, wy, '', const(m, 0.0055, -1200, 1000), '', -1000, 1020), '', -820, 960), '', -620, 880)
    sway = mul(m, sin_node(m, phase, '', -420, 880), '', const(m, 6.8, -420, 980), '', -240, 880)
    disp_x = mul(m, sway, '', height_w, '', -40, 740)
    disp_y = mul(m, mul(m, sway, '', const(m, 0.45, -240, 1020), '', -40, 920), '', height_w, '', 140, 860)
    wpo = append2(m, append2(m, disp_x, '', disp_y, '', 320, 780), '', const(m, 0.0, 320, 880), '', 500, 800)
    out_prop(wpo, '', u.MaterialProperty.MP_WORLD_POSITION_OFFSET)

    return finish_master(m)


def build_cloth_master():
    m = create_master('M_AeralisCloth')
    m.set_editor_property('shading_model', u.MaterialShadingModel.MSM_DEFAULT_LIT)
    m.set_editor_property('two_sided', True)
    m.set_editor_property('blend_mode', u.BlendMode.BLEND_OPAQUE)
    m.set_editor_property('used_with_nanite', True)

    tint = vec_param(m, 'BaseColorFactor', (0.44, 0.042, 0.048, 1.0), -200, -160)
    out_prop(tint, '', u.MaterialProperty.MP_BASE_COLOR)
    out_prop(const(m, 0.78, -200, 0), '', u.MaterialProperty.MP_ROUGHNESS)

    wp = expr(m, u.MaterialExpressionWorldPosition, -1100, 260)
    wx = mask(m, wp, '', -900, 220, r=True)
    wy = mask(m, wp, '', -900, 320, g=True)
    tm = expr(m, u.MaterialExpressionTime, -1100, 440)
    p = sub(m, mul(m, add(m, wx, '', wy, '', -720, 260), '', const(m, 0.014, -720, 360), '', -540, 280), '',
            mul(m, tm, '', const(m, 4.6, -900, 440), '', -700, 460), '', -360, 340)
    rip_y = mul(m, sin_node(m, p, '', -180, 340), '', const(m, 8.0, -180, 440), '', 0, 340)
    rip_z = mul(m, cos_node(m, p, '', -180, 520), '', const(m, 3.0, -180, 620), '', 0, 520)
    wpo = append2(m, append2(m, const(m, 0.0, 0, 220), '', rip_y, '', 180, 300), '', rip_z, '', 360, 380)
    out_prop(wpo, '', u.MaterialProperty.MP_WORLD_POSITION_OFFSET)

    return finish_master(m)


def build_water_master(tex):
    m = create_master('M_AeralisWater')
    m.set_editor_property('shading_model', u.MaterialShadingModel.MSM_DEFAULT_LIT)
    m.set_editor_property('blend_mode', u.BlendMode.BLEND_OPAQUE)
    m.set_editor_property('used_with_nanite', True)

    wp = expr(m, u.MaterialExpressionWorldPosition, -1400, 0)
    wxy = mask(m, wp, '', -1200, 0, r=True, g=True)
    uv1 = mul(m, wxy, '', const(m, 1.0 / 950.0, -1200, -100), '', -1000, -80)
    uv2 = mul(m, wxy, '', const(m, 1.0 / 1900.0, -1200, 120), '', -1000, 120)

    pan1 = expr(m, u.MaterialExpressionPanner, -800, -80, speed_x=0.025, speed_y=-0.065)
    pan2 = expr(m, u.MaterialExpressionPanner, -800, 120, speed_x=-0.018, speed_y=-0.042)
    conn(uv1, '', pan1, 'Coordinate')
    conn(uv2, '', pan2, 'Coordinate')

    wn1 = tex_param(m, 'WaterNormal1', tex['water_nor_dx'], u.MaterialSamplerType.SAMPLERTYPE_NORMAL, -580, -120)
    wn2 = tex_param(m, 'WaterNormal2', tex['water_nor_dx'], u.MaterialSamplerType.SAMPLERTYPE_NORMAL, -580, 140)
    conn(pan1, '', wn1, 'Coordinates')
    conn(pan2, '', wn2, 'Coordinates')

    avg_n = normalize(m, mul(m, add(m, wn1, 'RGB', wn2, 'RGB', -280, 0), '', const(m, 0.5, -280, 120), '', -120, 20), '', 60, 20)
    out_prop(avg_n, '', u.MaterialProperty.MP_NORMAL)

    fres = expr(m, u.MaterialExpressionFresnel, -420, -340)
    deep_c = vec_param(m, 'DeepColor', (0.02, 0.22, 0.30, 1.0), -420, -560)
    sky_c = vec_param(m, 'ShallowSkyColor', (0.16, 0.52, 0.68, 1.0), -420, -440)
    out_c = lerp(m, deep_c, '', sky_c, '', fres, '', -120, -420)
    out_prop(out_c, '', u.MaterialProperty.MP_BASE_COLOR)
    out_prop(const(m, 0.08, -120, -240), '', u.MaterialProperty.MP_ROUGHNESS)
    out_prop(const(m, 0.75, -120, -160), '', u.MaterialProperty.MP_SPECULAR)

    return finish_master(m)


def build_dust_master():
    m = create_master('M_AeralisDust')
    m.set_editor_property('shading_model', u.MaterialShadingModel.MSM_UNLIT)
    m.set_editor_property('blend_mode', u.BlendMode.BLEND_ADDITIVE)
    m.set_editor_property('two_sided', True)
    m.set_editor_property('used_with_instanced_static_meshes', True)

    uv = expr(m, u.MaterialExpressionTextureCoordinate, -1100, -120)
    center = expr(m, u.MaterialExpressionConstant2Vector, -1100, -20, r=0.5, g=0.5)
    delta = sub(m, uv, '', center, '', -900, -80)
    dist_sq = add(m, mul(m, mask(m, delta, '', -720, -120, r=True), '', mask(m, delta, '', -720, -120, r=True), '', -540, -140), '',
                  mul(m, mask(m, delta, '', -720, -20, g=True), '', mask(m, delta, '', -720, -20, g=True), '', -540, -20), '', -360, -80)
    soft = power(m, clamp01(m, sub(m, const(m, 1.0, -360, 60), '', mul(m, dist_sq, '', const(m, 4.0, -360, 140), '', -180, 100), '', 0, 20), '', 160, 20), '', 2.2, 340, 20)

    wp = expr(m, u.MaterialExpressionWorldPosition, -1100, 340)
    wx = mask(m, wp, '', -900, 280, r=True)
    wy = mask(m, wp, '', -900, 380, g=True)
    wz = mask(m, wp, '', -900, 480, b=True)
    tm = expr(m, u.MaterialExpressionTime, -1100, 580)

    tw_p = add(m, mul(m, tm, '', const(m, 1.25, -900, 580), '', -700, 560), '',
               mul(m, add(m, wx, '', wz, '', -700, 320), '', const(m, 0.008, -700, 420), '', -520, 360), '', -340, 480)
    twinkle = add(m, const(m, 0.55, -160, 440), '', mul(m, sin_node(m, tw_p, '', -160, 540), '', const(m, 0.45, -160, 640), '', 20, 540), '', 200, 480)

    gold = const3(m, (1.8, 1.45, 0.65), 340, -140)
    em = mul(m, mul(m, gold, '', soft, '', 520, -40), '', twinkle, '', 700, 60)
    out_prop(em, '', u.MaterialProperty.MP_EMISSIVE_COLOR)

    # Gentle meandering 3D drift (75 cm).
    dp = add(m, mul(m, tm, '', const(m, 0.35, -900, 740), '', -700, 740), '',
             mul(m, wx, '', const(m, 0.0031, -900, 840), '', -700, 840), '', -520, 780)
    dq = add(m, mul(m, tm, '', const(m, 0.28, -900, 940), '', -700, 940), '',
             mul(m, wy, '', const(m, 0.0029, -900, 1020), '', -700, 1020), '', -520, 960)
    dx = mul(m, sin_node(m, dp, '', -340, 780), '', const(m, 75.0, -340, 880), '', -160, 780)
    dy = mul(m, cos_node(m, dq, '', -340, 960), '', const(m, 75.0, -340, 1040), '', -160, 960)
    dz = mul(m, sin_node(m, dq, '', -340, 1120), '', const(m, 42.0, -340, 1200), '', -160, 1120)
    wpo = append2(m, append2(m, dx, '', dy, '', 40, 880), '', dz, '', 220, 960)
    out_prop(wpo, '', u.MaterialProperty.MP_WORLD_POSITION_OFFSET)

    return finish_master(m)


def set_vec(mi, name, rgb):
    return MEL.set_material_instance_vector_parameter_value(mi, name, u.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))

def set_tex(mi, name, texture):
    return MEL.set_material_instance_texture_parameter_value(mi, name, texture)

def set_scalar(mi, name, value):
    return MEL.set_material_instance_scalar_parameter_value(mi, name, float(value))


def upgrade_district_materials(tex, masters):
    sector = os.environ.get('AERALIS_ADD_SECTOR', '')
    paths = EAL.list_assets('/Game/Districts/' + sector, True, False)
    total = tinted = reparented = 0
    missed = []
    for key in sorted(str(k) for k in paths if '/Materials/' in str(k)):
        m = EAL.load_asset(key)
        if not isinstance(m, u.MaterialInstanceConstant):
            continue
        label = m.get_name().lower()
        tint = TINTS.get(label)

        if label in ('sod0', 'sod1', 'sod2', 'sod3', 'sod4', 'sod5', 'loam'):
            MEL.set_material_instance_parent(m, masters['grass'])
            if label == 'loam':
                set_tex(m, 'CloseColor', tex['grass_path_2_diff_1k'])
                set_tex(m, 'CloseNormal', tex['grass_path_2_nor_dx_1k'])
                set_tex(m, 'CloseRough', tex['grass_path_2_arm_1k'])
                set_scalar(m, 'CloseTiling', 1.0 / 340.0)
                set_scalar(m, 'NormalStrength', 0.95)
            elif label == 'sod4':
                set_tex(m, 'CloseColor', tex['leafy_grass_diff_1k'])
                set_tex(m, 'CloseNormal', tex['leafy_grass_nor_dx_1k'])
                set_tex(m, 'CloseRough', tex['leafy_grass_arm_1k'])
                set_scalar(m, 'CloseTiling', 1.0 / 680.0)
                set_scalar(m, 'NormalStrength', 0.80)
            else:
                set_tex(m, 'CloseColor', tex['Grass004_1K-JPG_Color'])
                set_tex(m, 'CloseNormal', tex['Grass004_1K-JPG_NormalDX'])
                set_tex(m, 'CloseRough', tex['Grass004_1K-JPG_Roughness'])
                set_scalar(m, 'CloseTiling', 1.0 / 480.0)
                set_scalar(m, 'NormalStrength', 0.85)
            set_tex(m, 'MacroColor', tex['aerial_grass_rock_diff_1k'])
            set_tex(m, 'MacroNormal', tex['aerial_grass_rock_nor_dx_1k'])
            set_tex(m, 'MacroARM', tex['aerial_grass_rock_arm_1k'])
            set_vec(m, 'BaseColorFactor', tint)
            reparented += 1; tinted += 1
        elif label in ('bark', 'oak', 'path'):
            pbr_map = {
                'bark': ('bark_willow', 1.15),
                'oak': ('rough_wood', 0.90),
                'path': ('cobblestone_floor_08', 1.05),
            }
            ph_id, n_str = pbr_map[label]
            MEL.set_material_instance_parent(m, masters['pbr'])
            set_tex(m, 'BaseColorTexture', tex[f'{ph_id}_diff_1k'])
            set_tex(m, 'NormalMap', tex[f'{ph_id}_nor_dx_1k'])
            set_tex(m, 'ARMMap', tex[f'{ph_id}_arm_1k'])
            set_scalar(m, 'NormalStrength', n_str)
            set_vec(m, 'BaseColorFactor', tint)
            reparented += 1; tinted += 1
        elif label.startswith('fol') and len(label) == 5 and label in TINTS:
            MEL.set_material_instance_parent(m, masters['foliage'])
            set_vec(m, 'BaseColorFactor', tint)
            reparented += 1; tinted += 1
        elif label in ('wheat', 'flowers'):
            orig_tex = MEL.get_material_instance_texture_parameter_value(m, 'BaseColorTexture')
            MEL.set_material_instance_parent(m, masters['crop'])
            if orig_tex:
                set_tex(m, 'BaseColorTexture', orig_tex)
            set_vec(m, 'BaseColorFactor', tint)
            reparented += 1; tinted += 1
        elif label == 'wine':
            MEL.set_material_instance_parent(m, masters['cloth'])
            set_vec(m, 'BaseColorFactor', tint)
            reparented += 1; tinted += 1
        elif label == 'river':
            MEL.set_material_instance_parent(m, masters['water'])
            reparented += 1
        else:
            if tint:
                options = MEL.get_vector_parameter_names(m)
                color = next((k for k in options if 'basecolorfactor' in str(k).lower().replace('_', '').replace(' ', '')), None)
                if color is None or not set_vec(m, color, tint):
                    missed.append(label)
                else:
                    tinted += 1

        MEL.set_material_usage_override(m, NANO, True, True)
        MEL.update_material_instance(m)
        save_asset(m)
        assert MEL.has_material_usage(m, NANO), key
        total += 1
        if total % 50 == 0:
            report('Saved', total)

    report('Total', total, 'reparented', reparented, 'tinted', tinted, 'unmatched', set(missed))
    assert total > 0 and not missed


def main():
    tex = import_pbr_textures()
    masters = {
        'grass': build_grass_master(tex),
        'pbr': build_pbr_master(tex),
        'foliage': build_foliage_master(tex),
        'crop': build_crop_master(tex),
        'tuft': build_grass_tuft_master(tex),
        'cloth': build_cloth_master(),
        'water': build_water_master(tex),
        'dust': build_dust_master(),
    }
    upgrade_district_materials(tex, masters)
    report('COMPLETE_MATERIALS')


try:
    if not globals().get('AERALIS_LIBRARY'):
        main()
except Exception:
    report(traceback.format_exc())
    raise
