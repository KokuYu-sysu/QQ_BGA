#version 330 core
#include "common.glsl"
in vec2 corner, target;
in vec4 seed, param;
out vec2 local;
flat out vec4 light;
flat out float crystal;
flat out float tail;
void main(){
    float id=float(gl_InstanceID);
    float speed=.61+.36*floor(seed.w*3.);
    // Fixed layer speeds avoid discontinuities as a new scene takes over.
    float dist=cam_z*speed;
    float stream=sphere*step(param.w,.35);
    // Five complete depth cycles rejoin the tunnel without a position jump.
    float rush=sat((t-104.)/10.26);
    if(stream>0.)dist+=285.*smoothstep(0.,1.,rush);
    float z=1.25+mod(57.*seed.x-dist,57.);
    float theta=TAU*seed.y;
    vec2 n=vec2(cos(theta),sin(theta));
    if(id<4096. && radar_shatter>0. && t<48.88){
        // Project the launch ring at the HUD radius at every depth.
        float age=smoothstep(47.55+.34*seed.z,48.85,t);
        float pull=smoothstep(.08+.23*param.z,.99,crush);
        float burst=sin(PI*min(1.,age*1.8));
        float radius=(.818+.035*(param.w-.5)+burst*(.035+.38*param.z))*(1.-pull);
        float spin=age*(seed.w-.5)*1.4+pull*(.62+seed.x);
        float depth=5.+seed.x*13.-burst*3.+pull*5.;
        vec3 spark=vec3(rot(spin)*n*radius*depth/focal(),depth);
        gl_Position=project(spark);
        float width=(.012+.053*pow(param.x,5.))*focal()/depth;
        gl_Position.xy+=corner*width*depth/vec2(asp(),1.);
        local=corner;
        tail=0.;
        crystal=.72;
        float glow=smoothstep(0.,.09,age)*(1.-smoothstep(.67,1.,pull));
        light=vec4(mix(ice,white,param.y),glow*(.28+1.5*param.y));
        return;
    }
    float oct=max(sq(n),sq(rot(.7854)*n));
    float R=(2.95+12.*seed.z*seed.z)/oct;
    vec2 ring=n*R;
    ring=rot(.14*sin(z*.24+t)+.09*cam_z*.07)*ring;
    vec3 pos=vec3(ring,z);
    float fade=smoothstep(1.25,3.,z)*(1.-smoothstep(48.,58.25,z));
    float size=.016+.076*pow(param.x,4.);
    float lum=(.16+1.6*pow(param.y,5.))*(.59+.62*kick+.24*treble);
    float s=seed.y<.5?-1.:1.;
    if(canyon>0.){
        vec2 xy=vec2(s*(3.4+10.*seed.z),28.*(param.z-.5));
        if(param.w>.8)xy=xy.yx;
        pos.xy=mix(pos.xy,xy,canyon);
        // Open before the first HUD tick. Keep distant streaks outside
        // its projected radius as well as clearing the physical cylinder.
        float clear=window(43.45,44.10,48.45,48.90);
        vec2 axis=normalize(pos.xy);
        float radius=5.2+10.*seed.z;
        pos.xy=mix(pos.xy,axis*radius,clear);
        fade*=1.-clear*(1.-smoothstep(.98,1.32,radius*focal()/z));
    }
    if(corridor>0.){
        // Three depth speeds from seed.w, two nested square cross sections.
        float angle=param.z<.68?0.:PI*.25;
        vec2 frame=rot(angle)*n*(3.2+11.*seed.z*seed.z)/sq(n);
        pos.xy=mix(pos.xy,frame,corridor);
        float glint=exp(-4.5*fract(4.*beats))*step(.75,param.y);
        size*=1.-.31*corridor;
        lum*=mix(1.,.46+glint*(.44+.35*treble),corridor);
        fade*=mix(1.,smoothstep(.18,.54,length(frame)*focal()/z)*step(.70,param.y),corridor);
    }
    if(horizon>0.){
        float x=(seed.z-.5)*51.;
        float h=bars[int(seed.z*31.99)];
        vec2 xy=vec2(x,s*(2.+1.35*param.z+.61*h+.38*sin(x*.79+z*.42+t*4.)));
        pos.xy=mix(pos.xy,xy,horizon);
        pos.xy*=vec2(1.-.35*curtain,1.-.22*curtain);
        lum*=1.-.42*horizon_accel;
        size*=1.-.22*horizon_accel;
    }
    float floaters=drift+airy*.8;
    if(floaters>0.){
        vec2 xy=vec2((seed.z-.5)*2.62,(param.z-.5)*1.7)*z;
        xy+=vec2(.41*sin(theta+t*.48),.33*cos(t*.66+theta)+airy*(t-32.));
        if(param.w<.91 && length(xy)<.28*z)xy+=n*.31*z;
        pos.xy=mix(pos.xy,xy,floaters);
        float depth=1.-smoothstep(1.,24.,z);
        size=mix(size,.012+.16*pow(param.x,23.)+.017*depth,floaters);
        lum*=mix(1.,.18+.28*depth,floaters);
        if(param.w<.105 && drift>0.){
            float a=theta*2.+t*.44;
            float orbit=param.z<.74?1.:1.16;
            vec2 twin=rot(.12*sin(t))*vec2(s*.27+.205*cos(a)*orbit,.239*sin(a)*orbit);
            twin*=1.+.019*seed.z;
            pos=mix(pos,vec3(twin*9.,9.+.51*cos(a)),drift);
            size=mix(size,.013+.017*param.x,drift);
            lum=mix(lum,.47+.41*param.y,drift);
            fade=mix(fade,1.,drift);
        }
    }
    if(aurora>0.){
        float x=(seed.y-.5)*4.18;
        float u=x+.19*t;
        float h=.31*sin(2.6*u)+.2*cos(4.7*u+.48*t)+.14;
        float offset=pow(seed.z,3.)*.8-.05+.078*sin(58.*u+z*.009);
        if(param.w>.62){h=-.57-.11*cos(3.*u);offset*=.48;}
        if(param.w>.87){h=(param.z-.5)*2.5;offset=0.;}
        vec2 xy=vec2(x,h+offset+.034*sin(t+theta*18.))*z/focal();
        pos.xy=mix(pos.xy,xy,aurora);
        size=mix(size,.012+.028*pow(param.x,6.)+step(.997,param.y)*.106,aurora);
        lum*=1.-aurora*(.42+.36*seed.z);
    }
    if(vortex>0.){
        float a=log(z)*2.39-2.8*t-(t-85.11)*(t-85.11)*.49;
        float spread=(param.z-.5)*(.15+seed.z*1.35);
        vec2 xy=rot(a+spread)*vec2(s*(3.6+.95*seed.z+1.4*(param.w-.5)),0.);
        pos.xy=mix(pos.xy,xy,vortex);
        lum*=1.-.72*vortex;
    }
    if(sphere>0.){
        float a=theta+.18*sin(t*.96+seed.z);
        vec3 dome=vec3(cos(a)*1.47,sin(a),.07+1.67*param.z)*(7.+seed.z*24.);
        dome.xy*=1.+.15*sin(dome.z+cam_z*.2);
        if(stream>0.){
            pos.xy=mix(pos.xy,n*vec2(4.2,2.8)*(.26+.74*seed.z),stream);
            size*=1.-.38*stream;
            lum*=1.-.48*stream;
        }else{
            pos=mix(pos,dome,sphere);
            size*=1.+sphere*.36;
        }
    }
    if(fracture>0.){
        pos.xy*=1.+fracture*(t-89.93)*2.6;
        size*=1.+fracture*3.;
    }
    float collapse=crush+charge;
    pos.xy=rot(charge*6.4)*pos.xy*(1.-.982*collapse);
    if(t<25.5){
        pos.xy*=.53+.47*smoothstep(17.57,24.81,t);
        size*=1.+.38*shatter*(1.-smoothstep(24.65,25.5,t));
    }
    float vanish=0.;
    if(monolith>0.){
        float u=smoothstep(0.,.44+.56*param.w,monolith);
        vec3 voxel=vec3(target*vec2(.106,-.106),7.95+1.1*param.x);
        voxel.xz=rot(.16*sin((t-122.1)*1.9))*(voxel.xz-vec2(0.,8.5))+vec2(0.,8.5);
        bool dust=param.z<.15;
        if(dust){
            float a=theta+(t-122.)*(.35+.4*seed.w);
            voxel=vec3(5.2*cos(a),3.*sin(a),8.5+1.1*sin(a*2.));
            voxel.xy*=.85+.52*seed.z;
        }
        pos.xy=rot(u*(4.6+1.8*seed.w))*pos.xy;
        pos.z=mix(pos.z,voxel.z,u*.76);
        pos=mix(pos,voxel,u);
        pos.xy+=disperse*vec2((param.x-.36)*9.,(param.z-.46)*7.);
        size=mix(size,dust?.009+.016*param.x:.029,u)*(1.-disperse*.63);
        vanish=dust?smoothstep(123.70,123.88,t):smoothstep(.76,1.,u);
        float ember=step(.997,param.y)*smoothstep(123.73,124.18,t)*(1.-smoothstep(124.74,125.54,t));
        lum=mix(lum,dust?.026+.24*pow(param.y,5.):.11,u)*(1.-vanish)+1.23*ember;
        fade=mix(fade,1.,monolith);
    }
    size*=1.-.29*speedcore-.15*surge;
    lum*=1.-.48*speedcore-.33*surge;
    if(id<2304. && t>=22.4 && t<25.5){
        vec3 rand;
        vec2 cell;
        float angle,fly;
        vec3 fragment=fragmentCenter(id,rand,cell,angle,fly);
        float merge=1.-window(22.4,22.78,23.77+.4*rand.y,25.5);
        // Convert terminal coordinates into the moving camera's view space.
        fragment.xy=rot(-roll)*(fragment.xy*2.68-viewOffset()*fragment.z)/focal();
        vec3 launch=fragment;
        launch.z=max(.22,launch.z);
        pos=mix(launch,pos,merge);
        size=mix(.04,size,merge);
        fade=mix(smoothstep(.1,.8,fragment.z)*smoothstep(23.27,24.48,t),fade,merge);
    }
    float stretch=(.012+.014*kick+.013*speedcore+.007*surge)*(1.-monolith);
    stretch+=horizon*(.003+.004*horizon_accel)+.003*corridor;
    stretch*=1.-.92*max(max(aurora,drift),max(vortex,sphere));
    stretch*=.23+.77*param.w;
    stretch=mix(stretch,.003+.009*param.z,stream);
    vec3 vel=vec3(pos.y*charge*3.,-pos.x*charge*3.,-vz*speed);
    if(stream>0.)vel.z-=285.*6.*rush*(1.-rush)/10.26;
    vec4 head=project(pos),back=project(pos-vel*stretch);
    vec2 ratio=vec2(asp(),1.);
    vec2 delta=(head.xy/head.w-back.xy/max(.2,back.w))*ratio;
    float len=length(delta);
    float width=clamp(size*focal()/pos.z,1.48/resolution.y,.17);
    tail=smoothstep(width*.65,width*1.82,len);
    vec2 dir=len>.00001?delta/len:vec2(1.,0.);
    vec2 b=corner*width;
    float iceMode=max(drift,aurora);
    crystal=iceMode*smoothstep(.72,.98,param.x)+fracture;
    b.y*=mix(1.,.62+.38*cos(theta+t*.36),iceMode);
    b=rot((theta+.42*(t-60.)*seed.w)*iceMode)*b;
    vec2 streak=dir*(corner.x*width-(1.-corner.x)*.5*len)+vec2(-dir.y,dir.x)*corner.y*width;
    head.xy+=mix(b,streak,tail)*head.w/ratio;
    gl_Position=head;
    local=corner;
    vec3 tint=mix(blue,ice,pow(param.y,3.));
    tint=mix(tint,white,step(.974,param.w)*.67);
    tint=mix(tint,mix(mix(blue,ice,param.z),white,.76*step(.94,param.w)),corridor);
    lum*=1.-smoothstep(26.,59.,pos.z)*.93;
    lum*=mix(space,1.,monolith)*(1.-smoothstep(123.75,124.54,t)*step(param.y,.997));
    light=vec4(tint,lum*fade*(1.-.45*lasers));
}
