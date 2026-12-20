#version 330 core
#include "common.glsl"
uniform int mode;
uniform float shot_energy[8];
in vec2 corner,target;
out vec3 obj;
out vec2 uv;
flat out vec4 style;
flat out vec3 dims;

vec3 path(float k,float side){
    float u=k*.15;
    float a=u*.49+3.7*t+.22*mid;
    vec2 line=vec2(side*(3.4+1.28*sin(a)),side*(2.65*sin(a*.77+side)+.67*cos(a*1.48)));
    // Keep the near ends clear of the optical axis through quarter turns.
    return vec3(rot(-roll*speedcore)*line,u+1.);
}

// Two screen-aligned quads per shot. Perspective is fixed at the muzzle
// so neither camera roll nor the kick zoom can drag a bolt off its rail.
void fireBolt(float id,float side,int face){
    float rate=id<16.?2.:4.;
    float offset=.25*mod(floor(id*.5),4.);
    float phase=beats*rate+offset;
    float u=fract(phase)/.42;
    float key=mod(floor(phase),64.)*24.+id;
    float energy=shot_energy[int(offset*4.)+(rate==2.?0:4)];
    float threshold=(id<8.?.14:id<16.?.59:.64)+.31*hash(key+71.);
    float gain=lasers*smoothstep(threshold-.12,threshold+.04,energy);
    if(u>=1. || gain<.001 || (face==1 && u>=.25)){
        gl_Position=vec4(3.,3.,3.,1.);
        return;
    }
    vec3 origin=vec3(side*(11.5+3.*hash(key+14.)),9.*(hash(key+16.)-.5),5.5+14.*hash(key+18.));
    vec3 dir=normalize(vec3(-side,.42*(hash(key+20.)-.5),-.18+.35*hash(key+22.)));
    float distanceFlown=u*(24.+10.*hash(key+24.));
    float body=9.+7.*hash(key+26.);
    float scale=.983*asp()*origin.z/abs(origin.x);
    vec2 start=origin.xy*scale/origin.z;
    vec2 p;
    if(face==0){
        vec3 head=origin+dir*distanceFlown;
        vec3 tail=origin+dir*max(0.,distanceFlown-body);
        vec2 tip=head.xy*scale/max(head.z,.5), rear=tail.xy*scale/tail.z;
        vec2 along=normalize(tip-start+vec2(-side*.00001,0.));
        p=mix(rear,tip,.5+.5*corner.x)+vec2(-along.y,along.x)*corner.y*.042;
        uv.x=1.-(1.-corner.x)*min(1.,distanceFlown/body);
        gain*=1.-smoothstep(.81,1.,u);
    }else{
        p=start+corner*vec2(.23,.14);
        gain*=1.-smoothstep(0.,.25,u);
    }
    style=vec4(gain,energy,float(face),u);
    gl_Position=vec4(p/vec2(asp(),1.),0.,1.);
}

void main(){
    float id=float(gl_InstanceID), j=floor(id*.5), signX=mod(id,2.)*2.-1.;
    float h=hash(id+23.);
    int face=gl_VertexID/6;
    vec3 coord=vec3(corner,face%2==0?-1.:1.);
    if(face/2==1)coord=coord.zxy;
    if(face/2==2)coord=coord.yzx;
    vec3 center=vec3(0.);
    vec3 size=vec3(1.);
    float gain=1.,turn=0.,kind=h;
    uv=corner;
    if(mode==0){
        // Four beveled rails per portal, three independently animated banks.
        float k=floor(id*.25), layer=floor(k/16.), ring=mod(k,16.);
        // The third bank takes over as the dome's regular portal layer.
        bool warp=t>=94.76 && corridor>0.;
        bool domeBank=warp && layer==2.;
        if(domeBank){layer=0.;k=ring;}
        float dz=4.8;
        float z=mod(ring*dz-cam_z+(warp?layer*2.4:0.),16.*dz)+.45;
        float radius=(3.05+layer*.32)*(1.-kick*.055);
        turn=mod(id,4.)*PI*.5+(1.-horizon)*(.038*z+gate_angle*(layer==1.?-1.:1.)+
               layer*.48+speedcore*.06*z);
        if(t>89.93 && t<94.76){
            float dt=t-(ring==0.?91.14:(ring==1.?92.35:93.55));
            z=2.1-17.*dt;
            gain=step(ring,2.)*(1.-smoothstep(.1,.22,dt))*smoothstep(-1.3,-.58,dt)*step(layer,.01)*2.4;
        } else {
            gain=gate_density*(layer==0.?1.:speedcore+.6*surge);
        }
        float thickness=.033+.026*kick+.046*horizon+.014*surge+.022*speedcore;
        if(domeBank){
            gain=.38*sphere;
        }else if(warp){
            float spin=.15*sin(.8*(t-94.76));
            float angle=layer==0.?spin:PI*.25-spin;
            float pulse=exp(-5.*fract(beats));
            float opening=1.-corridor;
            turn=mod(id,4.)*PI*.5+angle;
            radius=(3.28+.48*layer)*(1.+.055*pulse+1.4*opening);
            thickness=.017+.009*pulse;
            gain=(gate_density-.38*sphere)*(layer==0.?1.:.67)*(1.-mod(ring,2.));
            gain*=1.-smoothstep(12.,39.,z);
        }
        size=vec3(radius+thickness,thickness,.06);
        center=vec3(0.,radius,z);
        gain*=smoothstep(.5,2.,z)*(1.-smoothstep(19.,67.,z));
        kind=hash(k+8.);
    }else if(mode==1){
        float row=mod(j,38.);
        float layer=floor(j/38.);
        float z=mod(row*2.2-cam_z+layer*.71,83.6)+1.;
        float y=mod(layer,6.)-2.5;
        float w=.36+.78*h;
        size=vec3(w,1.+3.7*hash(j+7.),.46+.58*hash(id+61.));
        center=vec3(signX*(4.4+.81*h+floor(layer/6.)*3.94),y*5.+h*1.6,z);
        if(layer>=12.)center.xy=center.yx;
        center.x+=signX*(1.-canyon_walls)*14.;
        gain=canyon_walls*smoothstep(1.,4.,z)*(1.-smoothstep(33.,84.,z));
    }else if(mode==2){
        float x=mod(j,80.)-39.5;
        float z=mod(floor(j/80.)*.82-cam_z,64.*.82)+1.;
        float fft=bars[int(mod(abs(x)*.77,32.))];
        float pulse=mix(cos(TAU*beats-.23*z),cos(2.*TAU*beats-.36*z),horizon_accel);
        float crest=sin(x*.38+.39*z+t*3.)*.36+.21*cos(.54*x-.75*z+t)+.94*fft+.21*pulse;
        float y=3.63-crest;
        float spread=1.-.35*curtain;
        size=vec3(.378*spread,.46+.19*fft,.375);
        center=vec3(x*.82*spread,signX*y*(1.-.22*curtain),z);
        gain=horizon*(1.-smoothstep(34.,53.,z))*(1.-crush)*(1.+.4*treble+.21*pulse);
        kind=hash(j);
    }else if(mode==3){
        float amp=bars[int(j)];
        float z=5.7+j*1.16;
        float y=.23+amp*(2.6+.143*j);
        center=vec3(signX*(5.65+j*.043),y-3.45-.056*j,z);
        size=vec3(.61,y,.51);
        gain=sphere;
        kind=hash(j);
    }else if(mode==4){
        float stair=floor(id/5.);
        int part=gl_InstanceID%5;
        bool top=stair==39.;
        center=stairPosition(stair);
        // Boxes use half-extents. Extend the landing behind the last riser.
        if(part==0){
            size=vec3(top?4.2:2.7,.07,top?1.30:.54);
            if(top)center.z+=.76;
        }else if(part==1){
            size=vec3(top?4.1:2.6,.24,.08);
            center.yz+=vec2(-.24,-.46);
        }else if(part==2){
            size=vec3(top?4.25:2.725,.0225,.06);
            center.yz+=vec2(.045,-.55);
        }else{
            size=vec3(.041,top?.97:.53,.066);
            center+=vec3((part==3?-1.:1.)*(top?4.05:2.85),size.y,-.48);
        }
        float retreat=smoothstep(85.11,86.10,t);
        // Slip below the prism's lower tip as the camera levels out.
        center.y-=9.7*smoothstep(85.11,85.85,t);
        center.z+=4.*retreat;
        gain=skyway*smoothstep(.8,2.,center.z)*(1.-smoothstep(.03+.52*stair/39.,1.,retreat));
        kind=float(part);
    }else if(mode==5){
        center=vec3(target*vec2(.106,-.106),8.5);
        center.xy*=1.+.018*kick;
        size=vec3(.047,.047,.48);
        float dt=max(0.,t-123.70);
        float d=smoothstep(.0,.73,dt+.14*h-.14);
        center+=d*vec3((h-.34)*10.,(hash(id)-.43)*8.,(hash(id+19.)-.5)*8.);
        size*=1.-.93*d;
        coord.xy=rot(d*h*8.)*coord.xy;
        gain=smoothstep(.32+.31*h,.51+.48*h,monolith)*(1.-smoothstep(.13,.51+.31*h,dt));
    }else if(mode==6){
        float k=j;
        float index=k+.5+.5*corner.x;
        vec3 p=path(index,signX);
        vec3 tangent=path(index+.5,signX)-path(index-.5,signX);
        vec3 normal=normalize(cross(p,tangent));
        center=p+normal*corner.y*(.085+.032*treble);
        size=vec3(0.);
        // Interpolate fade and distance across each strip, including its endpoints.
        coord=vec3(ribbons*smoothstep(1.4,3.6,p.z)*(1.-smoothstep(18.,44.,p.z)),corner.y,p.z);
    }else if(mode==7){
        fireBolt(id,signX,face);
        return;
    }else if(mode==8){
        // Two square-based pyramids sharing a waist.
        float a=j*PI*.5+prism_angle;
        vec2 base=rot(a)*vec2(corner.x,1.);
        float v=.5+.5*corner.y;
        center=prismCenter();
        uv.x*=1.-v;
        coord=vec3(base.x*(1.-v),signX*1.68*v,base.y*(1.-v));
        size=vec3(.55+.68*prism+.88*smoothstep(85.11,89.93,t));
        size*=1.+prism_vib*(.18*prism_pulse+.05*sin(t*95.));
        gain=prism;
    }
    obj=coord;
    vec3 p=center+size*coord;
    p.xy=rot(turn)*p.xy;
    if(mode==5){
        p.z-=8.5;
        p.xz=rot(.16*sin((t-122.1)*1.9))*p.xz;
        p.yz=rot(.078)*p.yz;p.z+=8.5;
    }
    style=vec4(gain,kind,float(face),p.z);
    if(mode==3)style.w=bars[int(j)];
    if(mode==4)style.w=floor(id/5.);
    dims=size;
    gl_Position=project(p);
    if(gain<.001)gl_Position=vec4(3.,3.,3.,1.);
}
