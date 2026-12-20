#version 330 core
#include "common.glsl"
in vec2 uv;
out vec4 color;

float noise(vec2 p){
    vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
    return mix(mix(hash2(i),hash2(i+vec2(1,0)),f.x),
               mix(hash2(i+vec2(0,1)),hash2(i+1.),f.x),f.y);
}
float cloud(vec2 p){
    mat2 M=mat2(1.61,1.21,-1.21,1.61);
    float a=.53*noise(p);p=M*p+7.;
    a+=.27*noise(p);p=M*p-11.;
    return a+.135*noise(p)+.065*noise(M*p);
}
vec3 stars(vec2 p,float scale){
    vec2 g=p*scale;
    vec2 i=floor(g);
    float h=hash2(i);
    vec2 f=fract(g)-.2-.6*vec2(hash2(i+4.),hash2(i+44.));
    float d=sq(f);
    float k=step(.73,h)*(.5+.48*cos(t*1.7+351.*h));
    float edge=scale/resolution.y;
    vec3 light=ice*(1.-smoothstep(.0,.022+edge,d));
    if(h>.994)light+=white*.64*exp(-d*6.)*(exp(-abs(f.x)*84.)+exp(-abs(f.y)*84.));
    return light*k;
}
// Angular density variation along the viewing cone and layered axial scatter.
vec3 hyperBeam(vec2 p,float r,float a){
    float u=smoothstep(22.4,24.81,t);
    float aperture=.035+.27*u+.71*pow(u,18.)*exp(-pow(abs(t-24.81)/.152,2.));
    float power=aperture/(r+.005);
    float shafts=noise(vec2(a*56.,t*4.))*.65+noise(vec2(a*159.,t*2.))*.35;
    float core=1.-smoothstep(aperture*.6,aperture*1.37,r);
    vec3 col=white*core*3.+ice*.24*power+blue*power*(.41+2.*shafts*shafts);
    col+=ice*exp(-abs(p.y)*90.)*1.32+blue*exp(-abs(p.y)*13.)*.62;
    col+=white*band(r-aperture*1.38,.003)*.41;
    return col;
}
vec3 lattice(vec2 p){
    // Map camera rays to spherical longitude/latitude, animate shell parallax.
    vec3 v=normalize(vec3(p,1.08));
    vec2 g=vec2(atan(v.x,v.z),asin(v.y))*vec2(13.,11.);
    g.y+=.09*cam_z; g.x+=t*.32;
    vec2 f=abs(fract(g+.5)-.5);
    float lines=1.-smoothstep(.0,.018,min(f.x,f.y));
    float dots=1.-smoothstep(.024,.046,sq(f));
    float r=length(p);
    float rings=1.-smoothstep(.0,.021,abs(fract(log(r+.05)*5.-cam_z*.12)-.5));
    return blue*(.12*lines+.052*rings)+ice*dots*(.6+hash2(floor(g+.5)));
}
vec3 radarScope(vec2 p){
    float f=radar_shatter;
    float seam=0.,holes=0.,chips=0.;
    if(f>0.){
        // Undo the inward spiral before sampling each broken piece of the HUD.
        float pull=smoothstep(.25,1.,f);
        p=rot(-1.18*pull)*p/max(.035,1.-pull);
        float r=length(p);
        float sector=atan(p.y,p.x)*24./TAU+12.;
        vec2 tile=vec2(floor(sector),floor(r*3.));
        float seed=hash2(tile+7.);
        float angle=(tile.x-11.5)*TAU/24.;
        vec2 axis=vec2(cos(angle),sin(angle));
        vec2 cell=floor(p*36.);
        float h=hash2(cell);
        float pixel=sq(fract(p*36.)-.5);
        float gap=min((.5-abs(fract(sector)-.5))*r*TAU/24.,(.5-abs(fract(r*3.)-.5))/3.);
        float burst=smoothstep(.0,.23,f)*(1.-smoothstep(.18,.42,f));
        seam=burst*(1.-smoothstep(.001,.005,gap)+.28*step(.455,pixel)*step(.75,h));
        seam*=smoothstep(.04,.31,r)*(1.-smoothstep(.90,.95,r));
        float drift=f*(.12+.32*seed);
        vec2 pivot=axis*(tile.y+.5)/3.;
        p=pivot+rot(f*(seed-.5)*1.8)*(p-pivot-axis*drift);
        p+=f*vec2(sin(t*43.+seed*75.),cos(t*59.+seed*42.))*.021;
        p+=f*(vec2(h,hash2(cell+19.))-.5)*.087;
        holes=smoothstep(h*.7,h*.7+.25,f);
        chips=step(.42,h)*step(pixel,.425)*smoothstep(.07,.48,f);
    }
    float r=length(p),az=atan(p.y,p.x)/TAU;
    float sweep=fract(radar_angle/TAU-az);
    float disc=smoothstep(.015,.08,r)*(1.-smoothstep(.81,.824,r));
    float wedge=exp(-sweep*mix(22.,5.8,radar_speed))*disc;
    float needle=exp(-abs(fract(sweep+.5)-.5)*r*680.)*disc;
    float tick=abs(fract(az*120.+.5)-.5);
    float major=step(.90,cos(TAU*az*24.));
    float scale=(1.-smoothstep(.042,.084,tick))*smoothstep(.834,.838,r)
                 *(1.-smoothstep(.859+.037*major,.863+.037*major,r));
    float arcs=step(.22,fract(az*12.-beats*.25))*band(r-.929-.016*kick,.003);
    vec3 scope=ice*(.93*band(r-.465,.002)+1.35*band(r-.818,.0025));
    scope+=blue*(.46*band(r-.448,.0015)+.7*band(r-.905,.0015));
    scope+=ice*scale*(.77+major)+ice*arcs*(.64+1.51*kick);
    scope+=wedge*(blue*.36+vec3(.02,.81,1.)*radar_speed+ice*exp(-sweep*68.));
    scope+=white*(1.7*needle+exp(-abs(r-.818)*120.-sweep*250.));
    float debris=exp(-abs(r-.82)*23.)+.48*exp(-abs(r-.465)*33.)+.54*wedge;
    return (scope+ice*chips*debris+white*seam)*(1.-holes);
}
void main(){
    if(space==0.){color=vec4(0.,0.,0.,1.);return;}
    vec2 q=(uv*2.-1.)*vec2(asp(),1.),p=rot(-roll)*(q-viewOffset());
    float r=length(p),a=atan(p.y,p.x);
    float mist=cloud(p*2.4+vec2(.04*t,.024*t));
    float shafts=noise(vec2(54.*a,cam_z*.03))*noise(vec2(22.*a,t*.24));
    float energy=.6+.5*kick+.2*mid;
    vec3 c=vec3(.003,.009,.023)+vec3(.005,.041,.125)*mist*mist;
    c+=blue*(.042+.14*shafts)*exp(-r*2.4)*(1.-monolith);
    c+=stars(p+.003*t,49.)*.44;
    if(t<25.5){
        float afterglow=1.-smoothstep(22.4,23.87,t);
        c+=blue*(.33+.6*split)*exp(-abs(p.x)*4.8)*afterglow;
        c+=white*(.16+.36*split)*exp(-abs(p.x)*29.)*afterglow;
        c+=beam*hyperBeam(p,r,a);
    }
    if(tunnel+canyon+surge>0.){
        float power=(.33*tunnel+.5*canyon+surge*1.3)*(1.-.84*airy)*(1.-fracture)
                    *(1.-smoothstep(0.,.58,monolith));
        c+=power*energy*(ice*.031/(.024+r)+white*.88*exp(-r*39.)+
            blue*exp(-abs(p.y)*110.-r*1.45)+ice*shafts*.20*exp(-r*.8));
    }
    if(corridor>0.){
        float breath=.54+.48*mid+.23*treble;
        float rayDist=abs(sin(8.*a))*r;
        float rays=band(rayDist,.004)*smoothstep(.05,.42,r);
        vec3 fog=vec3(.001,.018,.116)*(.5+2.8*mist*mist)*exp(-r*.47);
        vec3 star=white*3.*exp(-r*91.)+ice*.58*exp(-r*11.);
        star+=ice*exp(-abs(p.y)*305.-r*3.6)+ice*.51*exp(-abs(p.x)*314.-r*6.);
        c+=corridor*(fog+breath*(star+blue*.33*rays+blue*.14*shafts));
    }
    if(horizon>0. || sphere>0.){
        float y=abs(p.y);
        c+=(horizon+sphere*.54)*(ice*.46*exp(-y*23.)+white*exp(-y*132.)*1.4+
            blue*(.13+mist*.34)*exp(-y*5.5));
        c+=curtain*(blue+ice*noise(vec2(240.*p.x,t*3.)))*exp(-abs(p.x)*3.);
    }
    if(drift+aurora+monolith>0.){
        vec2 u=rot(.42)*p;
        float f=noise(vec2(27.*u.x/(3.-u.y),t*.12));
        float light=pow(f,3.)+.22*noise(vec2(131.*u.x/(3.-u.y),t*.08));
        c+=(drift+.32*monolith)*(.03+light)*ice*(.48+.44*p.y)*(.25+.34*mist)
           *(.23+.77*smoothstep(.18,1.1,r));
        c+=stars(p-.009*t,22.)*(drift+aurora+monolith);
        c+=blue*(drift+.72*monolith)*.12*exp(-2.*r*r);
        vec2 nucleus=rot(-.12*sin(t))*p;
        float twin=length(vec2(abs(nucleus.x)-.39,nucleus.y));
        c+=drift*(white*exp(-twin*84.)+ice*exp(-twin*16.)*.27+ice*band(nucleus.y,.0018)*.37);
    }
    if(aurora>0.){
        float x=p.x+.19*t;
        float h=p.y-.31*sin(2.6*x)-.2*cos(4.7*x+.48*t)-.14;
        float curtainLight=noise(vec2(x*86.,t*.4))*.58+.56;
        float valley=abs(p.y+.57+.11*cos(x*3.));
        c+=aurora*(ice*exp(-abs(h)*21.)*.13+blue*curtainLight*exp(-abs(h-.14)*5.)*.35+
            blue*pow(mist,3.)*.59+ice*.15*exp(-valley*7.)+stars(p,79.)*.54);
        if(skyway*prism>0.){
            vec3 summit=prismCenter();
            vec2 d=p-summit.xy*focal()/summit.z;
            float halo=length(d);
            c+=skyway*prism*(ice*.63*exp(-halo*6.)+blue*.28*exp(-halo*2.8)
                +white*.32*exp(-abs(d.y)*128.-abs(d.x)*4.));
        }
    }
    if(sphere>0. || airy>0.)c+=lattice(p)*(sphere+airy*.6);
    if(vortex>0. || prism>0.){
        float w=cos(2.*a+4.78*log(max(.01,r)/5.95)+5.6*t+.98*(t-85.11)*(t-85.11));
        c+=vortex*(blue*(.13+.13*w)*exp(-r*1.52)+ice*.036/(.06+r));
    }
    float impl=crush+charge;
    c+=impl*(white*.068/(.01+sq(p))+blue*shafts/(.2+r))*impl;
    c+=white*flash*(.04+.62*exp(-r*2.6))+blue*flash*(.18+.45*shafts)*exp(-r*1.1);
    c+=fracture*ice*(band(p.y-.48*sin(t*10.)+.14*p.x,.004)+band(p.y,.002));
    // Square shock-front with beat-locked expansion.
    float phase=fract(beats*(1.+step(56.16,t)*step(t,58.58)));
    float echo=sq(rot((aurora+vortex)*.7854)*p);
    float wave=band(echo-.11-phase*1.62,.0025)*(1.-phase)*exp(-echo*1.35);
    c+=ice*wave*shock*(.72+aurora*2.)*(1.-monolith)*(1.-.92*drift);
    if(prism_vib>0.){
        vec3 center=prismCenter();
        float diamond=sq(rot(.7854)*(p-center.xy*focal()/center.z));
        float age=fract(sub_phase);
        float front=.28+.86*age;
        float rings=band(diamond-front,.004)+.43*band(diamond-front-.17,.002);
        c+=prism_vib*(ice+white*prism_pulse)*rings*(1.-age)*1.45;
    }
    float dt=max(0.,t-123.7);
    float impact=band(echo-.16-.68*(1.-exp(-38.*dt))-1.65*dt,.005);
    c+=window(123.70,123.73,124.05,124.44)*(ice*1.6+white*.8)*impact*impact;
    if(radar>0.){
        c=mix(c,c*mix(.42,1.,radar_shatter)+radarScope(p),radar);
    }
    if(charge>0.){
        float ticks=step(.75,fract(a*32.+t*2.))*step(.833,r)*step(r,.875);
        c+=charge*ice*(ticks+band(r-.81,.0015)+step(.2,sin(a*8.+t*9.))*band(r-.91,.002));
    }
    color=vec4(c*space,1.);
}
