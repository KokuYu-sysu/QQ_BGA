#version 330 core
#include "common.glsl"
in vec2 corner;
out vec2 screenUV,local;
flat out vec4 tile;
flat out float side;
mat3 turn(vec3 a){
    vec3 c=cos(a),s=sin(a);
    return mat3(c.z,s.z,0,-s.z,c.z,0,0,0,1)*mat3(c.y,0,-s.y,0,1,0,s.y,0,c.y)*
           mat3(1,0,0,0,c.x,s.x,0,-s.x,c.x);
}
void main(){
    float id=float(gl_InstanceID);
    vec2 cell;
    vec3 rand;
    float a,fly;
    vec3 p=fragmentCenter(id,rand,cell,a,fly);
    side=sign(cell.x);
    local=corner;
    vec2 q=corner*.5;
    // Extend only the two interior edges to cover a meandering cut.
    if(abs(cell.x)<1. && corner.x*side<0.)q.x-=side*.46*crack;
    vec2 origin=(cell+q)/18.;
    screenUV=origin;
    p.x-=side*.006*crack*(1.-smoothstep(16.37,16.88,t));
    mat3 hinge=turn(vec3(0.,a,0.));
    mat3 r=hinge*turn((rand-.5)*fly*10.);
    p+=r*vec3(q/18.,0.);
    tile=vec4(fly,rand.x,abs(r[2].z),rand.y);
    gl_Position=vec4(p.xy*2.68/vec2(16./9.,1.),p.z*.999-.1,p.z);
}
