uniform sampler3D vapour;
// Analytic ellipsoid interval, followed by 22 strata with 3D erosion and
// short-range optical depth toward the sun. Occlude against the scene.
void mistBank(inout vec3 c, vec3 rd, float geometry, vec3 center,vec3 span,float density,float year){
    vec3 wind=vec3(.916,.296,.007);
    vec3 orig=eye-center-wind*year;
    vec3 invSpan=1./span;
    vec3 shifted=orig*invSpan;
    vec3 q=rd*invSpan;
    float a=dot(q,q);
    float k=dot(q,shifted);
    float d=k*k-a*(dot(shifted,shifted)-1.17);
    if(d<.0)return;
    float halfWidth=sqrt(d)/a;
    float near0=max(.0,-k/a-halfWidth);
    float far0=min(geometry,-k/a+halfWidth);
    if(far0<=near0 || near0>573.)return;
    float ft=1.-smoothstep(343.,573.,near0);
    float stride=(far0-near0)/22.;
    float n=fract(52.982*fract(.06711056*gl_FragCoord.x+.00583715*gl_FragCoord.y+.09127*focal));
    float distance=near0+stride*(.358+.271*n);
    vec3 passing=vec3(0.);
    float trans=1.;
    float sheen=pow(sat(dot(sun,rd)),7.);
    vec3 light=mix(vec3(1.11,1.051,.967),vec3(1.267,1.137,.995),sheen);
    vec3 halfLit=mix(vec3(.588,.711,.881),vec3(.768,.821,.918),.34+.5*sheen);
    vec3 ds=5.1*sun;
    for(int j=0;j<22;j++){
        vec3 pos=orig+rd*distance;
        vec3 pp=pos*invSpan;
        vec3 sig=(pos+center)*vec3(.023,.023,.029)+.0017*t;
        vec3 n0=textureLod(vapour,sig,.0).rgb;
        float profile=.715-dot(pp,pp);
        float cell=profile+1.967*(n0.r-.5)+.422*(n0.g-.5);
        if(cell>.002){
            vec2 n1=textureLod(vapour,sig*3.927+vec3(.77,.51,.92)-.0091*t,.0).rg;
            float puff=smoothstep(.02,.661,cell+.382*(n1.r-.531)+.236*(n1.g-.491));
            float up=textureLod(vapour,sig+ds*.024,.0).r;
            vec3 p2=pp+ds*invSpan;
            float dark=smoothstep(-.1,.93,.703-dot(p2,p2)+2.021*(up-.5));
            float direct=.974-.752*dark+.14*pp.z-.286*(n1.r-.5);
            vec3 tint=mix(halfLit,light,sat(direct));
            tint+=vec3(.095,.102,.16)*(1.-puff)*(.45+.55*sheen);
            float tau=1.-exp(-stride*density*ft*puff);
            passing+=trans*tau*tint;
            trans*=1.-tau;
        }
        distance+=stride;
        if(trans<.012)break;
    }
    c=c*trans+passing;
}
void airspace(inout vec3 col,vec3 ray,float z){
    if(eye.z<51. || mode==1)return;
    float power=smoothstep(51.,94.,eye.z);
    vec3 c=col;
    if(sc==1 && t<17.){
        mistBank(c,ray,z,vec3(-64.,-69.,149.),vec3(66.,33.,23.),.067,t);
        mistBank(c,ray,z,vec3(49.,-252.,119.),vec3(33.,27.,15.),.109,t);
        mistBank(c,ray,z,vec3(135.,-261.,152.),vec3(33.,28.,21.),.104,t);
    }else if(sc==2 && t<13.){
        mistBank(c,ray,z,vec3(-233.,21.,127.),vec3(87.,48.,29.),.126,t);
        mistBank(c,ray,z,vec3(-153.,-129.,136.),vec3(36.,27.,17.),.113,t);
        mistBank(c,ray,z,vec3(-118.,-179.,138.),vec3(29.,25.,14.),.127,t);
    }else if(sc==3 && t<15.){
        mistBank(c,ray,z,vec3(-91.,-52.,151.),vec3(56.,49.,21.),.09,t);
        mistBank(c,ray,z,vec3(-45.,-139.,167.),vec3(52.,39.,16.),.089,t);
        mistBank(c,ray,z,vec3(36.,-151.,185.),vec3(42.,26.,22.),.108,t);
    }else if(sc==4 && t<11.){
        mistBank(c,ray,z,vec3(206.,152.,123.),vec3(79.,50.,27.),.074,t);
        mistBank(c,ray,z,vec3(60.,325.,115.),vec3(41.,29.,17.),.092,t);
        mistBank(c,ray,z,vec3(122.,293.,119.),vec3(38.,27.,16.),.111,t);
    }else if(sc==5 && t>47.){
        float a=t-55.;
        mistBank(c,ray,z,vec3(288.,497.,114.),vec3(107.,74.,38.),.097,a);
        mistBank(c,ray,z,vec3(98.,329.,133.),vec3(66.,59.,27.),.071,a);
        mistBank(c,ray,z,vec3(107.,586.,119.),vec3(37.,34.,18.),.121,a);
        mistBank(c,ray,z,vec3(102.,516.,113.),vec3(38.,31.,18.),.123,a);
        mistBank(c,ray,z,vec3(79.,426.,173.),vec3(21.,24.,17.),.078,a);
    }
    col=mix(col,c,power);
}
