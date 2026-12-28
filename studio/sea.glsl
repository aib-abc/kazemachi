vec3 component(vec2 p,vec2 dir,float length0,float amplitude,float phase){
    float k=twopi/length0;
    float f=k*dot(dir,p)-sqrt(9.807*k)*t+phase;
    return amplitude*vec3(sin(f),k*dir*cos(f));
}
vec3 swell(vec2 p,float depth){
    // Refraction of the swell by long cross-wind patches.
    vec2 gust=noise2(p*.069+vec2(.019,-.041)*t)-.5;
    vec2 shear=noise2(p*.193+vec2(.037,-.142)*t+gust*.679)-.5;
    p+=2.43*gust+.713*shear;
    p+=vec2(.523,.456)*sin(p.yx*vec2(.257,.316)+.518*sin(p.xy*.532+t*.351)+vec2(1.22,.87)*t*.574);
    vec3 a=component(p,vec2(.312,.95),7.53,.121,1.3);
    a+=component(p,vec2(-.692,.722),4.91,.082,.783);
    a+=component(p,vec2(.151,-.988),2.89,.058,.582);
    a+=component(p,vec2(.921,.391),1.685,.032,3.407);
    float under=sc==5?mix(.49,.85,smoothstep(63.,168.,p.y)):1.;
    a+=component(p,vec2(-.542,-.84),.974,.012,4.807);
    a.yz*=mix(.998,.547,smoothstep(42.,187.,depth))*(.964+.274*shear.x+.199*gust.y);
    
    float bow=1.-smoothstep(18.,64.,depth);
    float shore=1.-smoothstep(13.,36.,depth);
    float state=sc==5?1.24:.83;
    // Three independent wind directions deform the crest phase. Wavelengths
    // are in metres, angular frequencies follow the deep-water dispersion law.
    vec2 point=p-.726*shear-1.64*gust;
    a+=state*bow*vec3(.58,.191,.191)*a;
    a+=state*bow*component(point,vec2(-.213,.977),2.261,.059,1.18);
    a+=state*bow*component(point,vec2(.591,-.807),1.349,.037,2.412);
    a+=state*shore*component(point,vec2(.413,.911),.791,.016,4.21);
    a+=state*shore*component(point,vec2(-.573,.82),.529,.0074,1.17);
    return a*under*(.884+.11*cos(t*.476+.071*p.y))*(1.-smoothstep(190.,362.,depth));
}
