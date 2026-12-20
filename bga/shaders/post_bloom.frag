#version 330 core
#include "common.glsl"
uniform sampler2D src, glow, reticle, captions;
uniform int stage;
uniform float cursor_x;
in vec2 uv;
out vec4 color;

vec3 aces(vec3 x){
    return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);
}
void main(){
    vec2 d=1./vec2(textureSize(src,0));
    vec3 c=texture(src,uv).rgb;
    if(stage<=1){
        vec3 sum=4.*c+texture(src,uv+d).rgb+texture(src,uv-d).rgb+
                 texture(src,uv+vec2(d.x,-d.y)).rgb+texture(src,uv+vec2(-d.x,d.y)).rgb;
        c=sum*.125;
        if(stage==0)c*=smoothstep(.08,.89,max(c.b,c.r));
    }else if(stage==2){
        vec2 v=d*.72;
        c=texture(src,uv+vec2(v.x,0.)).rgb+texture(src,uv-vec2(v.x,0.)).rgb+
          texture(src,uv+vec2(0.,v.y)).rgb+texture(src,uv-vec2(0.,v.y)).rgb;
        c=.194*c+.48*texture(glow,uv).rgb;
    }else{
        vec2 r=uv-.5;
        vec2 shift=ca*r*dot(r,r)*2.;
        c.r=texture(src,uv+shift).r;
        c.b=texture(src,uv-shift).b;
        c+=vec3(.145,.195,1.)*abs(c.b-texture(src,uv).b)*kick*.063;
        c+=bloom*texture(glow,uv).rgb;
        vec2 pixel=vec2(uv.x,1.-uv.y)*vec2(1920.,1080.);
        if(crosshair>0.){
            vec3 mark=texture(reticle,vec2(uv.x,1.-uv.y)).rgb;
            vec3 halo=vec3(0.);
            for(int i=0;i<8;i++)halo+=texture(reticle,vec2(uv.x,1.-uv.y)+rot(float(i)*.7854)*d*4.).rgb;
            c=mix(c,mark*mark*vec3(.88,1.3,2.)+halo*.032,crosshair);
        }
        if(signoff+charge+radar_caption>0.){
            float y=pixel.y-863.;
            float row=signoff>0.?3.:charge>0.?2.:1.;
            if(abs(y)<30. && abs(pixel.x-960.)<512.){
                vec3 label=texture(captions,vec2((pixel.x-448.)/1024.,(30.+y+60.*row)/240.)).rgb;
                c+=label*label*vec3(.63,.78,1.6)*(signoff+radar_caption+charge);
                if(sq(vec2(pixel.x-cursor_x,y))<10.){
                    float blink=window(124.53,124.58,124.86,124.91)+window(125.21,125.26,125.54,125.59);
                    c+=signoff*vec3(.08,.61,1.6)*blink;
                }
            }
        }
        c*=1.-.64*dot(r,r);
        c=sqrt(aces(c));
        c=mix(c,vec3(.72,.94,1.),.24*invert);
        c+=vec3(.04,.09,.13)*invert*dot(r,r);
        c+=space*(hash2(gl_FragCoord.xy)-.5)/255.;
    }
    color=vec4(c,1.);
}
