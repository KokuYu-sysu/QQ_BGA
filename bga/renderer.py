"""ModernGL 3.3 offscreen linear HDR pipeline, deterministic at any time."""
from pathlib import Path
from math import floor

import moderngl as gl
import numpy as np

from . import terminal_assets as assets
from . import BEAT, OFFSET
from .timeline import eval_timeline
from .audio_analysis import Audio

SHADERS = Path(__file__).with_name('shaders')
PARTICLES = 40960


class Renderer:
    def __init__(self, width=1920, height=1080):
        self.size = (width, height)
        self.audio = Audio()
        try:
            ctx = self.ctx = gl.create_standalone_context(require=330)
        except Exception as e:
            raise RuntimeError("Cannot create OpenGL 3.3 core context. Check the active display driver.") from e
        print(ctx.info['GL_RENDERER'], ctx.info['GL_VERSION'], self.size, flush=True)
        common = (SHADERS/'common.glsl').read_text('utf8')

        def source(name):
            return (SHADERS/name).read_text('utf8').replace('#include "common.glsl"',common)

        def compile_program(name, screen=False):
            try:
                return ctx.program(vertex_shader=source(('fullscreen' if screen else name)+'.vert'),
                                   fragment_shader=source(name+'.frag'))
            except gl.Error as exc:
                raise RuntimeError(f'Shader program {name} failed:\n{exc}') from exc

        self.bg = compile_program('bg_space',True)
        self.post = compile_program('post_bloom',True)
        self.term = compile_program('terminal_split')
        self.particles = compile_program('particles')
        self.mesh = compile_program('gates_grid')
        self.background = ctx.vertex_array(self.bg, [])
        self.screen = ctx.vertex_array(self.post, [])
        quad = np.array([[-1,-1],[1,-1],[-1,1],[-1,1],[1,-1],[1,1]],'f')
        corners = (ctx.buffer(np.tile(quad,(6,1))), '2f', 'corner')
        points = assets.glyph()
        self.cell_count = len(points)
        cells = (ctx.buffer(np.resize(points,(PARTICLES,2))), '2f/i', 'target')
        seeds = np.random.default_rng(199).random((PARTICLES,8),dtype='f')
        self.cloud = ctx.vertex_array(self.particles, [corners,cells,(ctx.buffer(seeds),'4f 4f/i','seed','param')])
        self.geometry = ctx.vertex_array(self.mesh,[corners,cells])
        self.panels = ctx.vertex_array(self.term,[corners])
        self.bitmaps = {}

        def texture(size,dtype='f2'):
            tex=ctx.texture(size,4,dtype=dtype)
            tex.repeat_x=tex.repeat_y=False
            return tex

        self.hdr=ctx.framebuffer([texture(self.size)],ctx.depth_renderbuffer(self.size))
        self.result=ctx.framebuffer([texture(self.size,'f1')])
        def level(i):
            return ctx.framebuffer([texture((max(1,width>>i),max(1,height>>i)))])
        self.down=[level(i) for i in range(1,7)]
        self.up=[level(i) for i in range(5,0,-1)]
        self.bindings = {}
        for prog in (self.bg,self.post,self.term,self.particles,self.mesh):
            self.bindings[prog] = [(name,prog[name]) for name in prog if isinstance(prog[name], gl.Uniform)]
            if 'resolution' in prog:
                prog['resolution']=self.size
        for prog,names in ((self.term,['editorTex','logsTex','logoTex','captionTex']),
                           (self.post,['src','glow','reticle','captions'])):
            for index,name in enumerate(names):
                prog[name]=index

    def bitmap(self, factory, unit):
        if factory not in self.bitmaps:
            im=factory()
            if factory is assets.captions:
                # Measure actual ink, excluding the closing bracket's side bearing.
                right=im.crop((0,180,1024,240)).getbbox()[2]
                self.post['cursor_x']=448+right+12+10
            tex=self.ctx.texture(im.size,len(im.getbands()),im.tobytes())
            tex.repeat_x=False
            tex.repeat_y=factory is assets.streams
            if factory is assets.emblem:
                tex.filter=(gl.NEAREST,gl.NEAREST)
            self.bitmaps[factory]=tex
        self.bitmaps[factory].use(unit)

    def send(self, prog):
        for name,u in self.bindings[prog]:
            if name in self.state:
                if name=='bars':
                    u.write(self.state[name].astype('f',copy=False))
                else:
                    u.value=self.state[name]

    def scene(self):
        ctx,s=self.ctx,self.state
        self.hdr.use()
        self.hdr.clear(0,0,0,1,depth=1.)
        ctx.disable(gl.BLEND | gl.DEPTH_TEST)
        if s['space']>0 or (s['monolith']>0 and s['t']<125.54):
            self.send(self.bg)
            self.background.render(vertices=3)
            self.send(self.mesh)
            if s['lasers']>0:
                # Sample each staggered group at launch so a transient cannot
                # switch a bolt on/off in mid-flight, even when seeking.
                energy=[]
                for rate in (2,4):
                    for offset in (0.,.25,.5,.75):
                        beat=(floor(s['beats']*rate+offset)-offset)/rate
                        audio=self.audio.at(OFFSET+beat*BEAT)
                        energy.append(.56*audio['high']+.44*audio['flux'])
                self.mesh['shot_energy'].value=energy
            ctx.enable(gl.DEPTH_TEST)
            ctx.depth_func='<='
            ctx.enable(gl.BLEND)
            ctx.blend_func=gl.ONE,gl.ONE_MINUS_SRC_ALPHA

            def draw(mode,n,enabled):
                if enabled:
                    self.mesh['mode']=mode
                    vertices=12 if mode==7 else 6 if mode>=6 else 36
                    self.geometry.render(vertices=vertices,instances=n)

            draw(1,38*18*2,s['canyon_walls']>0)
            draw(2,80*64*2,s['horizon'])
            draw(3,64,s['sphere'])
            draw(4,40*5,s['skyway'])
            draw(5,self.cell_count,s['monolith']>.32 and s['disperse']<1)
            draw(8,8,s['prism'])
            draw(0,192,s['gate_density'] or 89.93<s['t']<94.76)
            draw(6,600,s['ribbons'])
            ctx.blend_func=gl.ONE,gl.ONE
            self.hdr.depth_mask=False
            ctx.disable(gl.DEPTH_TEST)
            draw(7,24,s['lasers']>0)
            ctx.enable(gl.DEPTH_TEST)
            self.send(self.particles)
            self.cloud.render(vertices=6,instances=PARTICLES)
            self.hdr.depth_mask=True
        if s['terminal']>0:
            ctx.disable(gl.DEPTH_TEST)
            ctx.enable(gl.BLEND)
            ctx.blend_func=gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA
            for i,f in enumerate((assets.editor,assets.streams,assets.emblem,assets.captions)):
                self.bitmap(f,i)
            self.send(self.term)
            self.panels.render(vertices=6,instances=64*36)
        ctx.disable(gl.BLEND | gl.DEPTH_TEST)

    def finish(self):
        self.send(self.post)
        stage=self.post['stage']
        src=self.hdr.color_attachments[0]
        for i,dest in enumerate(self.down):
            dest.use()
            src.use(0)
            stage.value=int(i>0)
            self.screen.render(vertices=3)
            src=dest.color_attachments[0]
        stage.value=2
        for dest,skip in zip(self.up,reversed(self.down[:-1])):
            dest.use()
            src.use(0)
            skip.color_attachments[0].use(1)
            self.screen.render(vertices=3)
            src=dest.color_attachments[0]
        self.result.use()
        self.hdr.color_attachments[0].use(0)
        src.use(1)
        if self.state['crosshair']:
            self.bitmap(assets.overlay,2)
        if any(self.state[k] for k in ('charge','radar_caption','signoff')):
            self.bitmap(assets.captions,3)
        stage.value=3
        self.screen.render(vertices=3)

    def frame(self,t):
        self.state=eval_timeline(t,self.audio.at(t))
        self.scene()
        self.finish()
        pixels=self.result.read(components=3,alignment=1)
        return np.frombuffer(pixels,'u1').reshape(self.size[1],self.size[0],3)[::-1]
