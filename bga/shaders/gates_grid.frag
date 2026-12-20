#version 330 core
#include "common.glsl"
uniform int mode;
in vec2 uv;
in vec3 obj;
flat in vec4 style;
flat in vec3 dims;
out vec4 color;
// Distance between the nearest two crystal cells in face-local coordinates.
float veins(vec2 p){
    vec2 nearest=vec2(10.);
    for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){
        vec2 g=vec2(x,y),cell=floor(p)+g;
        vec2 d=g+.12+.76*vec2(hash2(cell),hash2(cell+31.))-fract(p);
        float r=dot(d,d);
        nearest=vec2(min(nearest.x,r),min(nearest.y,max(nearest.x,r)));
    }
    return nearest.y-nearest.x;
}
void main(){
    float h=style.y;
    float edge=1.-sq(uv);
    float rim=1.-smoothstep(0.,max(.023,1.35*fwidth(edge)),edge);
    vec3 c;
    if(mode==0){
        c=mix(blue,ice,h)*(.35+.64*h+.34*kick+rim*.75);
        c+=white*.46*step(.94,abs(obj.x));
        c+=ice*(speedcore+horizon)*(.48+rim);
        c*=.83+.17*step(.12,fract(22.*obj.x));
        c=mix(c,ice*(.78+.56*rim)+white*(.14+.53*step(.96,abs(obj.x))),corridor);
    }else if(mode==1 || mode==3){
        vec2 grid=(style.z<2.?obj.xy*dims.xy:obj.zy*dims.zy);
        vec2 g=grid*(mode==3?3.2:4.6);
        float lit=hash2(floor(g)+h*258.);
        float lines=sq(fract(g)-.5);
        float plane=style.z<2.?.46:1.;
        float windows=step(.69,lit)*(.36+.74*lit)*(.36+treble);
        if(mode==3)windows=(.32+.68*lit)*(.63+.46*obj.y);
        c=blue*(.026+.077*h+windows*(1.-smoothstep(.29,.48,lines)))*plane;
        c+=ice*(.22+.49*h)*rim;
        c+=ice*step(.981,obj.y)*(.4+.51*h);
        if(mode==1)c+=blue*.37*step(.94,fract(grid.y*.8+.2*h));
        if(mode==3)c+=(ice*1.3+white*.94)*style.w*smoothstep(.93,.99,obj.y);
    }else if(mode==2){
        float face=style.z>=4.?1.:.28;
        c=blue*(.08+pow(h,4.)*.63)*face+ice*rim*(.16+.29*h);
        c+=ice*pow(h,12.)*.52*face;
    }else if(mode==4){
        float summit=step(38.5,style.w);
        float run=pow(.5+.5*cos(style.w*.63-TAU*beats*.5),6.);
        float x=abs(obj.x);
        float inlay=band(x-.91,.003)+.5*band(x-.94,.002);
        float glint=.5+.5*cos(13.*obj.x+style.w*.28);
        if(h==0.){
            float top=step(4.,style.z);
            c=blue*(.075+.12*glint+.22*top)+ice*(.14*rim+.45*inlay+.14*run);
            c+=ice*.38*top*band(x-.65,.004);
        }else if(h==1.){
            c=blue*(.027+.13*pow(.5+.5*obj.y,3.)+.046*glint);
            c+=ice*(.16*rim+.31*inlay+.12*run);
        }else if(h==2.){
            c=ice*(1.24+run)+white*(.56+.87*run+.64*pow(x,8.));
        }else{
            c=blue*.32+ice*(.18+.27*obj.y+.25*run)+white*(.46*rim+1.5*step(.87,obj.y));
        }
        c*=1.+.85*summit;
        color=vec4(c*style.x,style.x*(h==0.?.76:.97));
        return;
    }else if(mode==5){
        float fac=style.z<2.?1.:.19;
        c=mix(blue,ice,h*h)*(.21+.75*h+.17*obj.y+.33*kick)*fac;
        c+=ice*rim*.17+white*pow(h,18.)*.47;
        if(style.z>=2.)c+=blue*.24*step(.1,fract(obj.z*5.));
    }else if(mode==6){
        float d=abs(uv.y);
        float ticks=.8+.25*step(.35,fract(obj.z*1.2-t*9.));
        c=white*2.4*exp(-d*16.)+ticks*(blue*.74+ice*1.45*band(d-.86,.06));
        if(obj.x<.001)discard;
        color=vec4(c*obj.x,min(1.,obj.x));
        return;
    }else if(mode==7){
        float d=abs(uv.y);
        if(style.z<.5){
            float tip=smoothstep(.70,.98,uv.x);
            float core=1.-smoothstep(.055,.13+.08*tip,d);
            c=blue*2.1*exp(-5.*d)+ice*2.8*core;
            c+=white*(.64+4.*tip)*exp(-d*10.)+ice*tip*exp(-3.*d);
            c*=smoothstep(-1.,.18,uv.x);
        }else{
            c=white*6.*exp(-length(uv)*10.)+blue*2.*exp(-length(uv)*4.);
            c+=ice*exp(-4.*abs(uv.x)-55.*d)+ice*exp(-58.*abs(uv.x)-4.*d);
        }
        color=vec4(c*style.x,0.);
        return;
    }else{
        float span=max(.0001,.5*(1.-uv.y));
        float x=clamp(uv.x/span,-1.,1.);
        float cut=abs(x)-.55*(1.-uv.y);
        rim=1.-smoothstep(0.,.028,min(span-abs(uv.x),1.+uv.y));
        c=mix(blue,ice,h)*(.08+.74*pow(1.-abs(x),3.)+.26*step(0.,cut));
        c+=white*(rim+pow(abs(x),22.)+.5*band(cut,.011));
        c+=white*prism_vib*prism_pulse*(.7+1.1*rim);
        float stress=smoothstep(88.35,89.93,t);
        if(stress>0.){
            float d=veins(uv*vec2(5.,6.)+h*41.);
            float crackLight=exp(-d*49.)+.23*exp(-d*8.);
            c+=(white+ice)*crackLight*stress*(.47+prism_pulse+stress);
        }
    }
    color=vec4(c*style.x,min(1.,style.x));
}
