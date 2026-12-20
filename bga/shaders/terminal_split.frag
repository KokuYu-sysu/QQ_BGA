#version 330 core
#include "common.glsl"
uniform sampler2D editorTex,logsTex,logoTex,captionTex;
in vec2 screenUV,local;
flat in vec4 tile;
flat in float side;
out vec4 color;
float jag(float y,float n){
    float u=y/n;
    return mix(hash(floor(u)),hash(floor(u)+1.),fract(u))-.5;
}
vec3 ink(vec3 c){return c*c*vec3(.54,.7,1.65);}
void main(){
    vec2 p=screenUV*vec2(540.,-540.)+vec2(960.,540.);
    float x=p.x-960.;
    float prog=smoothstep(16.37,16.88,t);
    float cut=crack*(1.-smoothstep(prog-.03,prog,p.y/1160.));
    float fault=cut*(jag(p.y,39.)*17.+jag(p.y,11.)*8.+jag(p.y,3.)*2.);
    float seam=(x-fault)*side;
    if(seam<-.02)discard;
    float boot=smoothstep(1.25,1.68,t);
    float over=smoothstep(7.92,8.32,t);
    vec3 c=ink(texture(editorTex,p/vec2(1920.,1080.)).rgb)*boot;
    if(p.x>55. && p.x<68. && p.y>55. && p.y<80.)c+=ice*(1.-boot)*(.58+.42*cos(9.*t));
    float g=hash(floor(p.y/7.)+floor(t*32.)*133.);
    if(p.y>177. && p.y<min(862.,177.+(t-1.25)*720.) && (p.x<408.||p.x>1513.) && abs(x)<924.){
        float scroll=max(0.,t-1.75)*44.+max(0.,t-7.92)*441.+split*1600.;
        vec2 logUV=vec2(p.x<408.?p.x-32.:p.x-1510.+384.,p.y-177.+floor(scroll/24.)*24.);
        c+=ink(texture(logsTex,logUV/vec2(768.,2400.)).rgb)*(.68+.55*over*kick)*boot;
    }
    if(p.y>885. && p.y<944. && abs(x)<497.){
        float u=(x+496.)/31., v=(944.-p.y)/7.;
        float h=bars[clamp(int(u),0,31)]*8.;
        if(fract(u)<.91 && fract(v)<.72)c+=blue*(.095+.96*step(v,h+.6)*over)*boot;
    }
    if(p.y>871. && p.y<931. && p.x>1520. && p.x<1890.)
        c+=ink(texture(captionTex,vec2((p.x-1704.)/1024.+.5,(p.y-871.)/240.)).rgb)*smoothstep(12.75,12.85,t);
    vec2 l=vec2(x,p.y-487.)/(1.+.014*kick*over);
    vec3 j=vec3(0.);
    if(t>17. && t<22.4){
        j=chop(side);
        vec2 pivot=vec2(side*240.,0.);
        l=pivot+(l-pivot-j.xy*vec2(28.,14.))/(1.+.042*j.z);
        float slice=hash2(vec2(floor(p.y/6.),floor(beats*8.)+side*43.))-.5;
        l.x+=j.z*step(.34,abs(slice))*slice*34.;
    }
    if(g>.94)l.x+=glitch*39.*(g-.97)*28.;
    if(abs(l.x)<480. && abs(l.y)<270.){
        vec2 cell=floor(l/12.+.5);
        float seed=hash2(cell+135.);
        float delay=.60*seed+.40*(l.y+270.)/540.;
        float progress=sat((t-.9)/5.82);
        float show=smoothstep(delay-.023,delay+.015,progress);
        vec4 tex=texture(logoTex,l/vec2(960.,540.)+.5);
        float scan=abs(l.y-260.+520.*lock);
        vec3 logo=ink(tex.rgb)*(.76+.26*lock+.53*over*kick);
        if(j.z>0.){
            vec2 offset=vec2(side*(3.+12.*j.z),0.);
            vec2 atlas=vec2(960.,540.);
            float red=texture(logoTex,(l-offset)/atlas+.5).a;
            float cyan=texture(logoTex,(l+offset)/atlas+.5).a;
            float peak=smoothstep(.18,.76,j.z);
            logo*=1.+.45*j.z;
            logo+=peak*(vec3(.22,.38,1.35)*red+ice*cyan+white*.32*tex.a);
        }
        c+=logo*show*(1.+3.*exp(-scan*.064)*window(6.72,6.8,7.82,7.92));
        if(sq(l-cell*12.)<2.)c+=ice*(1.-show)*tex.a*smoothstep(.9,1.6,t)*(.2+.16*sin(seed*142.+t*7.));
        c+=ice*window(6.72,6.8,7.82,7.92)*band(scan,1.);
    }
    if(abs(x)<520. && abs(x)>36. && abs(p.y-490.)<352.){
        vec2 b=vec2(x,p.y)+vec2(0.,floor(t*18.)*53.);
        if(hash2(floor(b/9.))>.994 && sq(mod(b,9.)-4.)<3.)c+=ice*glitch*2.;
    }
    c*=.956+.044*cos(p.y*PI);
    float intensity=cut*(1.-.43*window(17.20,17.36,17.46,17.6));
    c+=intensity*(white*4.*exp(-seam*.68)+blue*(.5+split)*exp(-seam*.039));
    float burst=smoothstep(22.4,22.65,t);
    float rim=smoothstep(.83,.98,sq(local));
    float lit=sat(tile.x*4.+burst*.65);
    c+=lit*(blue*(.015+tile.y*.13)+ice*rim*(.42+tile.y*1.8)+white*pow(1.-tile.z,5.)*.6);
    c+=beam*blue*.13*exp(-length(screenUV)*1.6);
    color=vec4(c,terminal*(1.-.15*lit)*(1.-smoothstep(23.56+tile.w*.4,24.88,t)));
}
