"""Scene controls, floating-point environment maps and world-space dust."""
from pathlib import Path
import cv2
import numpy as np
import moderngl as gl


def settings(story, scene, night, technical):
    opts = dict(night=bool(night), softness=2.4, environment=0.32, hdri=None,
                reflection=float(night), plane=.5 if 5 <= scene <= 7 else -.01,
                volume=1.0 if night else .45, particles=0 if technical else 420,
                exposure=0., saturation=1.045, contrast=1.065, rain=bool(night and not technical))
    config = story.get('effects', {})
    for overrides in (config.get('default', {}), config.get('scenes', {}).get(str(scene), {})):
        unknown = overrides.keys() - opts.keys()
        if unknown:
            raise ValueError(f'Unknown effects: {unknown}')
        opts.update(overrides)
    if not (0 <= opts['particles'] <= 20000 and isinstance(opts['particles'], int)):
        raise ValueError('particles must be an integer in 0..20000')
    return opts


def panorama(night, path=None):
    if path:
        image = cv2.imread(str(Path(__file__).parent / path), cv2.IMREAD_UNCHANGED)
        if image is None or image.dtype != np.float32 or image.ndim != 3 or image.shape[2] != 3:
            raise ValueError(f'Expected a floating-point RGB .hdr panorama: {path}')
        return np.ascontiguousarray(image[..., ::-1])
    # Linear radiance panorama, row zero at the south pole.
    lat, lon = np.mgrid[-np.pi/2:np.pi/2:256j, -np.pi:np.pi:512j]
    y = np.sin(lat)
    direction = np.stack([np.cos(lat)*np.cos(lon), y, np.cos(lat)*np.sin(lon)], -1)
    sky = np.array([.08,.15,.36] if night else [.34,.64,1.1])
    ground = np.array([.038,.047,.076] if night else [.235,.19,.165])
    rgb = ground + (sky-ground)*np.clip(1.8*y+.45,0,1)[...,None]
    rgb += np.exp(-abs(y)*9)[...,None]*np.array([.49,.32,.16])*(.32 if night else 1.)
    key = np.array([-.83,1.,.38])
    lobe = np.maximum(direction @ (key / np.linalg.norm(key)), 0.)
    rgb += (lobe**380)[...,None]*np.array([4.,6.,11.] if night else [34.,25.,16.])
    return rgb.astype('f')


def environment(ctx, night, path):
    image = panorama(night, path)
    if path:  # conventional HDR files have the zenith at the top
        image = np.ascontiguousarray(image[::-1])
    tex = ctx.texture(image.shape[1::-1], 3, image.tobytes(), dtype='f4')
    tex.repeat_y = False
    tex.build_mipmaps()
    return tex


def dust(ctx, count, center, night, width):
    program = ctx.program(vertex_shader="""#version 330
    in vec3 seed;
    uniform vec3 center;
    uniform mat4 vp;
    uniform float seconds, width;
    out float fade;
    void main(){
        vec3 p=seed*vec3(18,9,18);
        p.x+=sin(seconds*.46+seed.z*35.)*.33;
        p.y=mod(p.y+seconds*.18,9.);
        vec3 world=center+p-vec3(9,3,9);
        gl_Position=vp*vec4(world,1.);
        float z=gl_Position.w;
        gl_PointSize=clamp(width*.027/max(.25,z),1.4,width*.014);
        fade=smoothstep(1.,3.,z)*(1.-smoothstep(9.,16.,z))
            *smoothstep(0.,.7,min(p.y,9.-p.y))*(.65+.35*sin(seed.y*83.+seconds*1.7));
    }""",fragment_shader="""#version 330
    in float fade;
    uniform vec3 tint;
    out vec4 color;
    void main(){
        float r=length(gl_PointCoord-.5);
        color=vec4(tint,fade*.56*(1.-smoothstep(.04,.5,r)));
    }""")
    program['center'] = tuple(center)
    program['width'] = width
    program['tint'] = (1.6,1.,.46) if night else (1.4,1.26,.94)
    seeds = ctx.buffer(np.random.default_rng(581).random((count,3),dtype='f'))
    vao = ctx.simple_vertex_array(program,seeds,'seed')
    def draw(target, matrix, seconds):
        program['vp'].write(matrix)
        program['seconds'] = seconds
        ctx.enable(gl.PROGRAM_POINT_SIZE)
        target.depth_mask = False
        ctx.blend_func = gl.SRC_ALPHA,gl.ONE,gl.ZERO,gl.ONE
        try:
            vao.render(gl.POINTS)
        finally:
            target.depth_mask = True
            ctx.blend_func = gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA
            ctx.disable(gl.PROGRAM_POINT_SIZE)
    return draw, [vao,seeds,program]
