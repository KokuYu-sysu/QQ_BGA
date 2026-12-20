uniform float t,beats,cam_z,vz,roll,pitch,yaw,fov,kick,treble,flux,bass,mid;
uniform float tunnel,canyon,horizon,drift,aurora,vortex,sphere,monolith;
uniform float lasers,canyon_walls,horizon_accel,corridor;
uniform float gate_density,gate_angle,ribbons,beam,shock,flash,invert,breakthrough;
uniform float crack,split,shatter,terminal,ca,bloom,crosshair,signoff,space;
uniform float airy,speedcore,finale,surge,crush,charge,curtain,skyway,disperse,radar,prism,fracture,glitch,lock;
uniform float radar_angle,radar_speed,radar_shatter,radar_caption;
uniform float prism_angle,prism_vib,prism_pulse,sub_phase;
uniform float bars[32];
uniform vec2 resolution;
const float PI=3.14159265, TAU=6.28318531;
const vec3 blue=vec3(.032,.35,1.65),ice=vec3(.16,.67,1.55),white=vec3(1.4,2.,2.6);
float sat(float x){return clamp(x,0.,1.);}
float sq(vec2 p){return max(abs(p.x),abs(p.y));}
float hash(float p){p=fract(p*.1031);p*=p+33.33;p*=p+p;return fract(p);}
float hash2(vec2 p){
    vec3 q=fract(p.xyx*vec3(.1031,.1030,.0973));
    q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);
}
mat2 rot(float a){float c=cos(a),s=sin(a);return mat2(c,s,-s,c);}
float asp(){return resolution.x/resolution.y;}
float focal(){return 1./tan(radians(fov*.5));}
vec2 viewOffset(){
    vec2 shake=.012*prism_pulse*smoothstep(87.5,89.93,t)*prism_vib*vec2(sin(t*133.),cos(t*151.));
    return vec2(yaw,-pitch)+shake;
}
vec3 stairPosition(float index){
    float k=index-26.*smoothstep(80.29,85.11,t);
    return vec3(0.,-3.2+.48*k,2.2+1.05*k);
}
vec3 prismCenter(){
    vec3 summit=stairPosition(39.)+vec3(0.,2.3,0.);
    vec3 center=mix(summit,vec3(0.,0.,8.),smoothstep(84.80,85.85,t));
    float ramp=smoothstep(87.,89.8,t),hit_id=floor(sub_phase);
    float tremor=prism_vib*(.08+.24*ramp)*(.45+.9*prism_pulse);
    center.xy+=tremor*vec2(sin(hit_id*19.7+t*88.),cos(hit_id*27.3+t*103.));
    center.z+=tremor*.65*sin(hit_id*11.3+t*117.);
    return center;
}
vec4 project(vec3 p){
    vec2 xy=rot(roll)*p.xy*focal()+viewOffset()*p.z;
    return vec4(xy/vec2(asp(),1.),p.z*1.002-.20,p.z);
}
float window(float a,float b,float c,float d){return smoothstep(a,b,t)*(1.-smoothstep(c,d,t));}
float band(float x,float thin){return thin/(abs(x)+thin);}

// Signed recoil and hit strength share the same subdivision on both passes.
vec3 chop(float side){
    float rate=2.+2.*step(.13,split)+4.*step(.58,split);
    float phase=beats*rate;
    float slot=floor(phase);
    vec2 rnd=vec2(hash(slot+93.*side),hash(slot+131.*side));
    float env=window(17.,17.67,22.31,22.40)*(.72+.28*split);
    float hit=sat(.41+.62*flux+.37*mid);
    float punch=env*hit*(.60+.40*exp(-3.6*fract(phase)));
    float dir=side*(1.-2.*mod(slot,2.));
    return vec3(dir*(.72+.28*rnd.x),sign(rnd.y-.5)*(.52+.48*rnd.y),1.)*punch;
}

// Both the editor and the first 2304 particles follow this path during the blast.
vec3 fragmentCenter(float id,out vec3 rand,out vec2 cell,out float angle,out float fly){
    cell=vec2(mod(id,64.),floor(id/64.))-vec2(31.5,17.5);
    float side=sign(cell.x);
    rand=vec3(hash(id+1.),hash(id+43.),hash(id+832.));
    float edge=1.-smoothstep(.5,6.,abs(cell.x));
    float detach=smoothstep(.13+.7*rand.z,1.,split)*edge*step(.38,rand.x);
    float blast=max(t-22.4,0.);
    fly=detach*.84+blast*(.058+.84*rand.y*rand.y);
    angle=side*split*(.67+.026*sin(beats*13.+split*25.));
    vec3 p=vec3(cell.x*cos(angle),cell.y,-cell.x*sin(angle))/18.;
    p.z+=2.68+split*.32;
    p.x+=side*(split*(.57+.018*sin(beats*13.+split*25.))+.006*crack);
    if(t>17.2 && t<22.4 && abs(cell.x)<22.){
        vec3 j=chop(side)*smoothstep(17.2,17.57,t)*(1.-smoothstep(15.,22.,abs(cell.x)));
        p.xy+=j.xy*vec2(.011,-.006);
        p.z-=j.z*.024;
    }
    vec2 dir=normalize(cell+vec2(side*6.,.01));
    p.xy+=fly*(dir*.74+(rand.zx-.5)*1.4)+blast*blast*.032*dir;
    p.z-=fly*1.83+blast*.07;
    p.xy+=viewOffset()*split*(1.-shatter);
    return p;
}
