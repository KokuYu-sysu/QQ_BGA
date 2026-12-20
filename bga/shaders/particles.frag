#version 330 core
#include "common.glsl"
in vec2 local;
flat in vec4 light;
flat in float crystal,tail;
out vec4 color;
void main(){
    float d=sq(local);
    float border=smoothstep(.65,.85,d);
    float shape=mix(.78+.31*border,.095+border*.83+.17*max(local.y,0.),crystal);
    shape*=mix(1.,.63+.37*local.x,tail);
    shape*=1.-.19*speedcore;
    color=vec4(light.rgb*light.a*shape,1.);
}
