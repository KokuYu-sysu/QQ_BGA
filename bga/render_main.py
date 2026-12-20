"""python -m bga.render_main --preview-grid | --segment START END | --full"""
import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess
from time import perf_counter

import imageio_ffmpeg
from PIL import Image, ImageDraw

from . import AUDIO, DURATION, OUT
from .renderer import Renderer
from .terminal_assets import font

KEYS = [(4.5,'01','Kernel boot'),(14.5,'02','Overclock'),(16.8,'02','Initial fracture'),
        (20.8,'03','Dimensional split'),(23.4,'03','Beam breakthrough'),
        (28.,'04','Warp tunnel'),(42.,'05','Matrix canyon'),(53.,'06','Mirrored horizon'),
        (59.5,'07','Zero gravity'),(66.5,'08','Quantum overdrive'),(75.5,'09','Aurora'),
        (88.,'09','Helix prism'),(94.5,'10','Final sync'),(108.5,'11','Spectrum dome'),
        (122.8,'11','Voxel monument'),(124.8,'12','Session terminated')]


def timestamp(t):
    return f'{int(t//60):02}:{t%60:05.2f}'


def preview():
    renderer=Renderer()
    folder=OUT/'keyframes'
    folder.mkdir(exist_ok=True,parents=True)
    w,h=960,540
    sheet=Image.new('RGB',(w*4,(h+61)*4),'#050e1b')
    d=ImageDraw.Draw(sheet)

    def frame_label(key):
        stamp,seg,title=key
        label=timestamp(stamp)
        # Keep the existing filename for side-by-side review of the 42s frame.
        slug='laser_canyon' if stamp==42. else title.lower().replace(' ','_')
        name=label.replace(':','-')+'_'+slug+'.png'
        return label,seg,title,folder/name

    jobs=[]
    # Compile and upload static atlases before timing draw + synchronous readback.
    renderer.frame(4.5)
    renderer.frame(28)
    renderer.frame(94.5)
    begin=perf_counter()
    elapsed=0.
    with ThreadPoolExecutor(4) as pool:
        for i,key in enumerate(KEYS):
            label,seg,title,path=frame_label(key)
            start=perf_counter()
            a=renderer.frame(key[0])
            elapsed+=perf_counter()-start
            im=Image.fromarray(a)
            jobs.append(pool.submit(im.save,path,compress_level=3))
            x,y=i%4*w,i//4*(h+61)
            sheet.paste(im.resize((w,h),Image.Resampling.LANCZOS),(x,y))
            d.rectangle((x,y+h,x+5,y+h+59),'#38b6ff')
            d.text((x+23,y+h+31),label,font=font(26,'consolab'),fill='#8ae8ff',anchor='lm')
            d.text((x+185,y+h+31),title.upper(),font=font(24,'bahnschrift'),fill='#e8faff',anchor='lm')
            d.text((x+w-25,y+h+31),'SEG  /  '+seg,font=font(21),fill='#4cc3ff',anchor='rm')
            print(path.name, 'RGB mean',round(a.mean(),2),flush=True)
        for job in jobs:
            job.result()
    if renderer.ctx.error!='GL_NO_ERROR':
        raise RuntimeError("OpenGL error rendering contact sheet")
    sheet.save(OUT/'preview_contact_sheet.png',compress_level=3)
    print(f'1080p render + readback {len(KEYS)/elapsed:.2f} FPS | PNG and sheet included {perf_counter()-begin:.2f}s')


def encode(start,end,width,height,fps,out):
    renderer=Renderer(width,height)
    out.parent.mkdir(exist_ok=True,parents=True)
    frames=round((end-start)*fps)
    duration=end-start
    cmd=[imageio_ffmpeg.get_ffmpeg_exe(),'-hide_banner','-loglevel','error','-y',
         '-f','rawvideo','-pix_fmt','rgb24','-s',f'{width}x{height}','-r',str(fps),'-i','pipe:0',
         '-ss',str(start),'-t',str(duration),'-i',str(AUDIO),'-map','0:v:0','-map','1:a:0',
         '-c:v','libx264','-crf','16','-preset','medium','-pix_fmt','yuv420p',
         '-c:a','aac','-b:a','320k','-af','apad','-t',str(duration),'-shortest',
         '-movflags','+faststart',str(out)]
    elapsed=0.
    begin=perf_counter()
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as pipe:
        for i in range(frames):
            mark=perf_counter()
            a=renderer.frame(start+i/fps)
            error=renderer.ctx.error
            if error!='GL_NO_ERROR':
                raise RuntimeError(f'{error} at frame {i}')
            elapsed+=perf_counter()-mark
            pipe.stdin.write(a.tobytes())
            if (i+1)%120==0:
                print(f'{i+1}/{frames}',flush=True)
        pipe.stdin.close()
        if pipe.wait():
            raise RuntimeError('ffmpeg encoding failed')
    print(out,f'{frames} frames | render {frames/elapsed:.2f} FPS | end-to-end {frames/(perf_counter()-begin):.2f} FPS')


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    mode=ap.add_mutually_exclusive_group(required=True)
    mode.add_argument('--preview-grid',action='store_true')
    mode.add_argument('--segment',nargs=2,type=float,metavar=('START','END'))
    mode.add_argument('--full',action='store_true')
    ap.add_argument('--width',type=int,default=1920)
    ap.add_argument('--height',type=int,default=1080)
    ap.add_argument('--fps',type=int,default=60)
    ap.add_argument('--out',type=Path)
    arg=ap.parse_args()
    if arg.preview_grid:
        preview()
    elif arg.full:
        encode(0,DURATION,1920,1080,60,arg.out or OUT/'QQ_BGA_1080p60.mp4')
    else:
        a,b=arg.segment
        if not (0<=a<b<=DURATION) or round((b-a)*arg.fps)<1:
            ap.error('Specify a non-empty segment within 0..126.11')
        if min(arg.width,arg.height)<2 or arg.width%2 or arg.height%2:
            ap.error('yuv420p requires positive even dimensions')
        encode(a,b,arg.width,arg.height,arg.fps,arg.out or OUT/'segment.mp4')


if __name__=='__main__':
    main()
