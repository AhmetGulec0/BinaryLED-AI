"""Geometry and display layout shared by the SDF generator and Transport driver."""

from pathlib import Path
import xml.etree.ElementTree as ET

WORLD = 'binaryled_bench'
WORLD_FILE = Path(__file__).with_name('workbench.sdf')
WEIGHTS = (128, 64, 32, 16, 8, 4, 2, 1)
LED_X = tuple(-.76 + i * .218 for i in range(8))
LED_Y = .29
LED_Z = .095
HIDDEN_Z = -.40
GLYPHS = ('abcdef', 'bc', 'abdeg', 'abcdg', 'bcfg', 'acdfg', 'acdefg', 'abc', 'abcdefg', 'abcdfg')
SEGMENTS = {'a': (0, .047, .028, .006), 'b': (.017, .025, .006, .039),
            'c': (.017, -.025, .006, .039), 'd': (0, -.047, .028, .006),
            'e': (-.017, -.025, .006, .039), 'f': (-.017, .025, .006, .039),
            'g': (0, 0, .028, .006)}
DIGITS = [(f'dec{i}', .30 + i * .060, -.26) for i in range(3)] + [
    (f'bin{i}', .21 + i * .058, -.40) for i in range(8)]
SEG_Z = .061


def sub(parent, tag, value=None, **attributes):
    child = ET.SubElement(parent, tag, attributes)
    if value is not None:
        child.text = str(value)
    return child


def model(world, name, pose):
    return body(sub(world, 'model', name=name), pose)


def body(entity, pose):
    sub(entity, 'static', 'true')
    sub(entity, 'pose', ' '.join(map(str, (*pose, 0, 0, 0))))
    return sub(entity, 'link', name='body')


def visual(link, name, at, shape, size, color, glow=False):
    part = sub(link, 'visual', name=name)
    sub(part, 'pose', ' '.join(map(str, (*at, 0, 0, 0))))
    geometry = sub(sub(part, 'geometry'), shape)
    if shape == 'box':
        sub(geometry, 'size', ' '.join(map(str, size)))
    else:
        sub(geometry, 'radius', size[0])
        if shape == 'cylinder':
            sub(geometry, 'length', size[1])
    material = sub(part, 'material')
    sub(material, 'ambient', color)
    sub(material, 'diffuse', color)
    if glow:
        sub(material, 'emissive', color)


LETTERS = {
    'P': ('110','101','110','100','100'), 'I': ('111','010','010','010','111'),
    'C': ('111','100','100','100','111'), 'O': ('111','101','101','101','111'),
    '2': ('110','001','010','100','111'), 'D': ('110','101','101','101','110'),
    'E': ('111','100','110','100','111'), 'B': ('110','101','110','101','110'),
    'N': ('101','111','111','111','101'), ' ': ('000',)*5,
}


def label(link, name, text, x, y, z, pitch, color):
    for letter, char in enumerate(text):
        for row, pixels in enumerate(LETTERS[char]):
            for column, pixel in enumerate(pixels):
                if pixel == '1':
                    visual(link, f'{name}_{letter}_{row}_{column}',
                           (x + (letter*4+column)*pitch, y-row*pitch, z),
                           'box', (pitch*.86, pitch*.86, .002), color, True)


def generate():
    sdf = ET.Element('sdf', version='1.9')
    world = sub(sdf, 'world', name=WORLD)
    for system, cls in [('physics', 'Physics'), ('user-commands', 'UserCommands'),
                        ('scene-broadcaster', 'SceneBroadcaster')]:
        sub(world, 'plugin', filename=f'gz-sim-{system}-system', name=f'gz::sim::systems::{cls}')
    scene = sub(world, 'scene')
    sub(scene, 'ambient', '.72 .76 .82 1')
    sub(scene, 'background', '.085 .11 .15 1')
    sub(scene, 'shadows', 'false')
    light = sub(world, 'light', name='work_light', type='directional')
    sub(light, 'diffuse', '.95 .98 1 1')
    sub(light, 'direction', '.2 .2 -1')
    gui = sub(world, 'gui')
    view = sub(gui, 'plugin', name='3D View', filename='MinimalScene')
    sub(view, 'engine', 'ogre2')
    sub(view, 'scene', 'scene')
    sub(view, 'camera_pose', '0 -1.36 2.15 0 1.03 1.5707963')
    props = sub(sub(view, 'gz-gui'), 'property', key='showTitleBar', type='bool')
    props.text = 'false'
    for name, filename in [('Scene Manager', 'GzSceneManager'), ('View Control', 'InteractiveViewControl')]:
        sub(gui, 'plugin', name=name, filename=filename)

    bench = model(world, 'electronics_workbench', (0, 0, 0))
    visual(bench, 'table_top', (0, 0, -.05), 'box', (2.12, 1.38, .10), '.13 .19 .24 1')
    visual(bench, 'led_strip', (0, .20, .010), 'box', (1.80, .40, .02), '.06 .09 .12 1')
    for i, (weight, x) in enumerate(zip(WEIGHTS, LED_X)):
        visual(bench, f'LED_{weight}_socket', (x, LED_Y, .027), 'cylinder', (.056, .026), '.23 .27 .30 1')
        visual(bench, f'LED_{weight}_lens_off', (x, LED_Y, LED_Z), 'sphere', (.040,), '.18 .15 .055 1')
        visual(bench, f'lead_{weight}', (x, .091, .025), 'box', (.008, .140, .006), '.58 .66 .70 1')
        visual(bench, f'330ohm_{weight}', (x, .086, .036), 'box', (.028, .065, .018), '.64 .45 .24 1')
        for j, color in enumerate(('.92 .40 .13 1', '.92 .40 .13 1', '.29 .15 .09 1')):
            visual(bench, f'band_{i}_{j}', (x, .106 - .018*j, .046), 'box', (.029, .008, .004), color)
        glow = model(world, f'led_on_{weight}', (x, LED_Y, HIDDEN_Z))
        visual(glow, 'lit_lens', (0, 0, 0), 'sphere', (.042,), '1 .80 .075 1', True)

    pico = model(world, 'Pico_2', (-.43, -.32, .02))
    visual(pico, 'pcb', (0, 0, 0), 'box', (.62, .32, .021), '.055 .34 .26 1')
    visual(pico, 'rp2350', (.065, .025, .027), 'box', (.105, .083, .030), '.025 .033 .042 1')
    visual(pico, 'usb', (-.265, 0, .037), 'box', (.080, .12, .050), '.65 .70 .75 1')
    for row in (-.133, .133):
        for i in range(18):
            visual(pico, f'pad_{row}_{i}', (-.235 + i*.029, row, .017), 'cylinder', (.009, .007), '.83 .64 .28 1')
    label(pico, 'silk', 'PICO 2', -.16, -.061, .019, .009, '.72 .95 .90 1')
    oled = model(world, 'SSD1306_OLED', (.40, -.33, .02))
    visual(oled, 'frame', (0, 0, 0), 'box', (.79, .34, .032), '.075 .19 .25 1')
    visual(oled, 'screen', (0, 0, .023), 'box', (.74, .285, .009), '.015 .031 .052 1')
    label(oled, 'dec', 'DEC', -.318, .090, .035, .009, '.29 .82 .88 1')
    label(oled, 'bin', 'BIN', -.318, -.050, .035, .009, '.29 .82 .88 1')
    for name, x, y in DIGITS:
        for char, (dx, dy, width, height) in SEGMENTS.items():
            segment = model(world, f'{name}_{char}', (x+dx, y+dy, HIDDEN_Z))
            visual(segment, 'pixel', (0, 0, 0), 'box', (width, height, .004), '.25 .91 1 1', True)
    ET.indent(sdf, space='  ')
    ET.ElementTree(sdf).write(WORLD_FILE, encoding='utf-8', xml_declaration=True)


if __name__ == '__main__':
    generate()
