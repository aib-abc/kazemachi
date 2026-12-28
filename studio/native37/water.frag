uniform sampler2D wakeMap;
in vec3 worldP;
in vec2 baseXY;
uniform vec2 screen;
out vec4 color;
void main(){
    vec3 q=worldP-eye;
    float d=length(q);
    vec3 ray=q/max(.0001,d);
    vec2 p=worldP.xy;
    vec3 wav=swell(baseXY,length(baseXY-eye.xy));
    float waterDark=0.;
    if(sc==5)waterDark=1.-smoothstep(78.,128.,p.y);
    vec2 plains=(p-coast.xy)/coast.z+.5;
    float land=texture(shoal,clamp(plains,vec2(.001),vec2(.999))).r;
    float faredge=smoothstep(.423,.5,max(abs(plains.x-.5),abs(plains.y-.5)));
    land=mix(land,146.,faredge);
    if(land<.0)land=.0;
    vec3 wake=texture(wakeMap,clamp(plains,.001,.999)).rgb*(1.-faredge);
    float shade=shadow(worldP,.81)*(1.-.427*wake.b);
    float swell0=smoothstep(.0,12.,land);
    float wind=.838+.097*cos(.251*t+p.y*.064);
    vec2 offset0=vec2(.828,-.492)*t;
    vec2 xz=p*vec2(.537,.893)+offset0*.63;
    float n=roughness(xz*.289);
    float large=roughness(p*.041+vec2(.007,.103)*t);
    vec2 a=noise2(xz*1.738+vec2(.27*t,-t*.77)+n*2.247)-.5;
    vec2 b=noise2(p*vec2(3.72,5.21)+offset0*.934+a*.65)-.5;
    vec2 c=noise2(p*vec2(11.13,14.31)-offset0*1.488+b*.457)-.5;
    vec2 e=noise2(p*vec2(34.3,40.6)+vec2(-.75,-.617)*t+c*.287)-.5;
    float it=1.-smoothstep(12.,148.,d);
    float it2=1.-smoothstep(1.6,33.,d);
    float v=1.-smoothstep(81.,693.,d);
    float closeup=1.-smoothstep(16.,53.,eye.z);
    vec2 micro=(a*.132+b*(.084+.047*it)+c*.146*it+e*.106*it2);
    vec2 facets=wav.yz*(.792+.425*n)+micro*(.52+.84*v)*wind;
    facets+=vec2(.038,.041)*(noise2(p*4.1+micro*3.41+t*.542)-.5)*it;
    facets+=vec2(.024,.076)*sin(p.y*7.95+micro*4.74+t*3.77)*it2;
    float wr=roughness(p*.137+n);
    // The near swell is steepest beneath the lens. Short capillary groups and
    // crescent-shaped facets refract reflected limestone and sun across the crest.
    float lowcam=(1.-smoothstep(2.14,13.76,eye.z))*(1.-smoothstep(8.17,37.39,d));
    if(sc==5)lowcam*=.439;
    if(sc==3||sc==4)lowcam*=.727;
    float shoulder=smoothstep(-.083,.184,wav.x+wr*.073);
    vec2 capillary=vec2(
      cos(dot(p,vec2(12.621,7.29))+4.31*a.y+1.11*c.y-t*12.63),
      sin(dot(p,vec2(6.243,-18.81))+4.91*b.x-t*11.27));
    facets+=lowcam*(wav.yz*(.381+.512*shoulder)+(.058+.098*shoulder)*capillary+.172*(b+c*.864));

    float nearSwell=(1.-smoothstep(16.,56.,d))*(1.-smoothstep(8.,21.,eye.z));
    if(nearSwell>.0001){
        float windface=dot(wav.yz,vec2(.387,-.922));
        float leg=smoothstep(-.14,.252,wav.x+.127*windface);
        vec2 g=p+vec2(1.107,.653)*wav.x+.157*a+.21*wav.zy;
        vec2 rip=vec2(.029,.078)*cos(dot(g,vec2(4.418,20.57))-14.73*t+.281*windface);
        rip+=vec2(-.041,.052)*sin(dot(g,vec2(-20.37,26.74))-18.29*t-.393*leg);
        rip+=vec2(.013,-.043)*sin(dot(g,vec2(16.13,-51.121))-22.41*t+.95*micro.x);
        vec2 folds=wav.yz*(.868+.226*leg)+1.414*micro+(.064+.074*leg)*capillary+rip;
        folds+=(a+.82*b)*.256*(.81+.69*leg);
        facets=mix(facets,folds,nearSwell*.893);
    }
    float sun0=clamp(.5+.5*dot(ray.xy,sun.xy),.0,1.);
    vec3 N=normalize(vec3(-facets,1.));
    vec3 r=reflect(ray,N);
    float grazing=1.-sat(-dot(N,ray));
    float fresnel=.048+.932*pow(grazing,4.48);
    float deep=land*(.533+.712*large+.19*wr)+.87*wav.x;
    float shallow=1.-smoothstep(3.7,66.,deep);
    vec3 colour=mix(vec3(.024,.232,.357),vec3(.043,.455,.573),smoothstep(.239,.771,large));
    colour=mix(colour,vec3(.037,.288,.473),smoothstep(43.,253.,deep)*.671);
    vec3 lagoon=mix(vec3(.011,.493,.544),vec3(.333,.869,.794),smoothstep(.21,.87,wr));
    float sand=1.-smoothstep(1.65,15.,deep);
    lagoon=mix(lagoon,vec3(.463,.854,.799),.581*sand);
    colour=mix(colour,lagoon,shallow);
    float net=caustics((p+facets*1.44)*1.17,t*1.21);
    float pearl=caustics(p*.53+facets*1.274,t*.81);
    float fresh=roughness(p*vec2(1.687,1.317)+.851*facets+offset0*.112)-.5;
    colour+=shallow*(.7+.3*it)*(vec3(.163,.417,.311)*fresh+vec3(.265,.28,.193)*((net-.13)*.56+(pearl-.116)*.68));
    colour*=.929+.157*n+wav.x*.18;
    colour*=mix(vec3(.394,.569,.69),vec3(1.06,1.033,1.),shade);
    if(waterDark>.0)colour*=mix(vec3(1.),vec3(.591,.777,.892),waterDark);
    vec3 skycol=sky(r);
    skycol=mix(vec3(.204,.573,.824),skycol,.84);
    vec3 ref=skycol;
    if(reflectionAmount>.001){
        vec2 uv=gl_FragCoord.xy/screen;
        vec2 dx=vec2(dot(vec3(facets,.0),rightV),dot(vec3(facets,.0),forwardV)-wav.x*.18);
        vec2 src=uv+dx*vec2(.412,.284)*(.38+.74*it);
        src+=vec2(.0023*n,.0021*wr);
        float ir=1.-smoothstep(.398,.527,max(abs(src.x-.5),abs(src.y-.5)));
        vec3 real=textureLod(mirrorMap,clamp(src,.001,.999),.0).rgb;

        vec3 around=vec3(r.xy,-r.z);
        float forward=dot(around,forwardV);
        vec2 optical=.5+.5*focal*vec2(dot(around,rightV)/ratio,dot(around,upV))/max(.071,forward);
        vec2 lens=abs(optical-.5);
        float inside=(1.-smoothstep(.371,.5,max(lens.x,lens.y)))*smoothstep(.08,.515,forward);
        vec3 secondary=textureLod(mirrorMap,clamp(optical,.001,.999),.37).rgb;
        float high=smoothstep(.23,.694,r.z);
        vec3 clean=mix(real,skycol,.127+.563*high);
        clean=mix(clean,secondary,inside*.79);
        float trough=1.-smoothstep(-.122,.167,r.z);
        vec3 shallowSky=mix(vec3(.042,.162,.232),vec3(.127,.526,.591),sat(shade*.44+n*.62));
        clean=mix(clean,shallowSky*mix(vec3(.772,.82,.976),vec3(1.),shade),trough*.81);
        real=mix(real,clean,.764*nearSwell);
        ref=mix(ref,real,reflectionAmount*(.964-.47*(1.-ir)));
    }
    float reflectance=clamp(fresnel*.904+.129+.092*shallow,.03,.914);
    float turn=smoothstep(.213,.713,abs(facets.x)-.413*facets.y);
    float gold=smoothstep(.582,.958,dot(ref,vec3(.337,.576,.087)));
    vec3 nearReturn=mix((ref-.417)*1.373+.371,ref*vec3(1.187,.954,.762),gold*.898);
    ref=mix(ref,nearReturn,lowcam*.953);
    reflectance+=lowcam*(.116*grazing+.272*turn);
    reflectance=min(.973,reflectance);
    float dive=smoothstep(-.247,.433,-facets.y+.49*wav.x);
    vec3 reef=colour*mix(vec3(.449,.662,.729),vec3(.696,1.073,.983),dive);
    reef+=vec3(.288,.863,.762)*(.614*net+.39*pearl)*(.23+.39*shallow);
    colour=mix(colour,reef,lowcam);
    float access=ambientLight(worldP,vec3(0.,0.,1.));
    colour*=.751+.279*access;
    float caveSky=smoothstep(.26,.83,access);
    ref=mix(vec3(.041,.116,.162),ref,(.26+.74*caveSky));
    ref=mix(ref,(ref-.451)*1.139+.441,it);
    reflectance*=1.-.46*smoothstep(55.,171.,d);
    vec3 out0=mix(colour,ref,reflectance);
    // Grazing highlights; a separate rough and fine reflected sun cone.
    float alignment=sat(dot(r,sun));
    vec3 halfway=safeUnit(sun-ray);
    float ndh=sat(dot(halfway,N));
    float spec1=pow(ndh,147.5);
    float gloss=pow(ndh,1812.)*1.78+pow(alignment,193.)*.214;
    float glitter=pow(sat(noise(p*1.385+vec2(-t*.762,t*.521)+micro*3.26)),10.)*pow(sun0,2.3)*(.4+.6*grazing);
    vec3 second=normalize(sun*vec3(.379,1.,1.)+vec3(-.121,.34,-.144));
    float fillHighlight=pow(sat(dot(r,second)),219.);
    float horizon=pow(sat(dot(r,normalize(vec3(-.13,.168,.14)))),31.);
    float suncatch=smoothstep(.729,.978,dot(ref,vec3(.234,.677,.089)));
    out0+=vec3(1.0,.914,.735)*(shade*(gloss+.224*spec1+.718*glitter)+(.42+.58*shade)*access*(.19*fillHighlight+.068*horizon+.095*suncatch*it));
    out0*=1.042+smoothstep(.12,.49,-facets.y)*.139-.138*smoothstep(.06,.39,facets.y);
    out0+=vec3(.096,.283,.303)*(1.-fresnel)*it2*sat((wav.x+.076)*3.09)*sat(.39+.86*shallow+.7*net);

    if(nearSwell>.0001){
        float quiet=sc==5?.669:1.;
        float lensEdge=1.-smoothstep(.188,.661,abs(dot(r,vec3(.077,-.603,.794))));
        float goldRay=smoothstep(.427,.896,dot(ref,vec3(.363,.542,.095)));
        float crest=smoothstep(-.067,.167,wav.x-.138*facets.y+.063*(wr-.5));
        float underside=smoothstep(-.306,.581,facets.y+.273*facets.x);
        float peak=smoothstep(.08,.61,smoothstep(.2,.886,facets.y)*.32+crest*.319+net*.437+pearl*.266);
        float clear=sat(.925*net+.699*pearl+.514*crest+.176*large);
        vec3 glass=out0*mix(vec3(.823,.943,1.039),vec3(.61,.718,.825),quiet*underside);
        glass*=.914+.177*clear+.101*(1.-grazing);
        glass+=vec3(.179,.514,.509)*peak*pow(clear,1.3)*(.45+.212*it2)*(.86-.433*grazing)*(1.-.52*underside);
        glass+=vec3(.039,.104,.109)*(.44+.552*shade)*net*(1.-grazing);
        float glint=pow(sat(.657*goldRay+.239*lensEdge+.21*gloss+.361*ndh*ndh),2.84);
        vec3 glints=vec3(.553,.345,.158)*glint*(.417+.631*crest);
        glints+=vec3(.357,.243,.171)*smoothstep(.567,.926,goldRay);
        float rimSun=pow(sat(dot(r,normalize(vec3(-.36,.817,.429)))),18.)*shade;
        glints+=vec3(.19,.118,.067)*rimSun;
        glints*=1.-.57*smoothstep(.071,.45,r.z);
        out0=mix(out0,glass+glints*(.349+.685*shade),nearSwell*quiet);
    }
    // Turbulence encircles the actual shoreline rather than the edge of a matte.
    float oscillation=sin(land*2.18-t*2.4+n*3.31+wav.y*4.);
    float froth=smoothstep(.45,.811,n+.41*oscillation+.18*fresh+.17*a.x);
    float foam=(1.-smoothstep(.08,2.93,land+.81*fresh))*(.172+.61*froth);
    foam+=.113*(1.-smoothstep(1.43,5.39,land))*sat(.44+oscillation)*sat(.53+1.5*b.x);
    vec3 white=mix(vec3(.436,.661,.731),vec3(.924,1.,1.012),shade);
    out0*=1.-.348*wake.r;
    foam+=wake.g*(.74+.87*fresh+.61*(n-.367)+.27*wav.z);
    out0=mix(out0,white,sat(foam));
    if(sc==5 && p.y<156.){
        float pool=poolLight(worldP);
        float cave=1.-smoothstep(85.,114.,p.y);
        float wakeLight=.41*smoothstep(.45,.751,n)+.61*smoothstep(.31,.844,b.y+.6*abs(facets.x));
        float small=smoothstep(.177,.57,net*.779+pearl*.26);
        float gold=pow(sat(dot(r,normalize(vec3(.31,.828,.341)))),41.);
        out0+=pool*(vec3(.063,.231,.226)*(.397+small*.75+net)+vec3(.923,.691,.378)*(.128+.09*pearl+.629*gold));
        out0+=vec3(.167,.742,.791)*(small+foam)*(.062+.318*cave*pool);
        float exitGlint=exp(-dot((p-vec2(-6.,101.))/vec2(8.,12.),(p-vec2(-6.,101.))/vec2(8.,12.)));
        out0=mix(out0,out0*vec3(1.199,1.016,.894)+vec3(.793,.361,.091)*(.47+.57*small+1.84*gold),exitGlint);
        out0*=1.-cave*(.163-.061*pool);
    }

    if(sc==1){
        // Slanting sunlight reflects off the edges of the sunlit limestone.
        float slant=1.-smoothstep(13.,64.,d);
        float rim=pow(sat(dot(r,normalize(vec3(-.511,.573,.541)))),3.4);
        float reflection=smoothstep(.374,.815,dot(ref,vec3(.38,.551,.069)));
        float glassTilt=smoothstep(.0,.627,abs(r.z-.15));
        float edgeLight=smoothstep(.158,.627,facets.y-.18*facets.x+.34*wr);
        float pale=pow(sat(.844*reflection+.448*rim),2.5);
        float sunPath=smoothstep(.15,.89,abs(dot(r,normalize(vec3(.618,.765,.321)))));
        float pearlTone=sat((.46+pale)*(.29+.62*reflection))*smoothstep(.48,.862,max(out0.r,out0.g));
        vec3 baseSea=out0*mix(vec3(.876,.912,.809),vec3(.941,1.021,.919),edgeLight);
        baseSea+=vec3(.007,.038,.012)*(.47+.53*edgeLight);
        baseSea=mix(baseSea,baseSea*vec3(1.34,.985,.871)+vec3(.194,.068,.045),pearlTone);
        baseSea+=vec3(.442,.233,.121)*pale*(.35+.696*glassTilt)*(.33+.71*edgeLight);
        baseSea+=vec3(.12,.227,.158)*smoothstep(.048,.41,wav.x)*sat(.15+.48*net+.44*pearl);
        baseSea+=vec3(.078,.099,.081)*sunPath*pow(sat(.227+.476*net+.21*n+.15*wr),3.);
        out0=mix(out0,baseSea,slant*.901*(1.-smoothstep(11.,44.,eye.z)));
    }
    if(sc>=2 && sc<=4){
        float light=smoothstep(.34,.91,ref.r);
        float warm=smoothstep(.38,.77,out0.r);
        float turned=smoothstep(-.24,.44,facets.y+wav.x*.331);
        float shallowGlass=smoothstep(.043,.919,sat(1.8*net+pearl*.38+turned*.336));
        vec3 tone=out0*mix(vec3(.865,.893,.813),vec3(1.069,1.014,.901),turned);
        tone+=vec3(.036,.087,.046)*(.212+.461*shallowGlass+.136*turned);
        tone=mix(tone,tone*vec3(1.176,1.02,.921)+vec3(.145,.062,.007),warm);
        tone+=vec3(.379,.216,.094)*pow(sat(.64*light+.36*warm+.116*turned),3.)*(.319+.517*shade);
        out0=mix(out0,tone,nearSwell*(sc==2?.872:.761));
    }
    if(sc==5 && p.y<120.){
        // Reflect a view cone through the actual northern throat of the cave.
        float left=smoothstep(18.,57.,p.y)*(1.-smoothstep(83.,108.,p.y));
        float travel=(108.-p.y)/max(.104,r.y);
        vec3 through=worldP+travel*r;
        vec2 cut=(through.xz-vec2(.88,11.2))/vec2(15.617,21.3);
        float l=dot(cut,cut);
        float hole=(1.-smoothstep(.69,1.155,l))*smoothstep(.098,.402,r.y)*smoothstep(.017,.087,r.z);
        float wall=exp(-.4*(through.x+10.)*(through.x+10.)/39.);
        float contour=smoothstep(.091,.714,r.z)*(.71+.31*n);
        float ripple=pow(sat(.023+.82*abs(facets.y)+.39*n+.414*pearl+.22*wr),2.02);
        float bright=pow(sat(.29+.793*abs(facets.y)-.133*facets.x+.257*wr),3.);
        float damp=smoothstep(.44,2.67,land);
        float distanceFade=(1.-smoothstep(31.,84.,d))*.88+.12;
        float contrast=smoothstep(-.086,.196,wav.x-facets.y*.17);
        float draw=smoothstep(-.39,.36,facets.y-.44*facets.x);
        vec3 caveSea=out0*(.59+.21*draw+.31*contrast);
        caveSea+=vec3(.089,.325,.233)*(.67*contrast+.33*net)*(.47+.55*ripple)*(.91-.81*draw);
        vec3 flash=mix(vec3(.663,.817,1.024),vec3(1.217,.742,.291),pow(wall,1.348));
        caveSea+=flash*hole*(.041+.304*contour+.433*ripple+.227*bright)*(.854+.443*draw);
        caveSea+=vec3(.145,.213,.38)*bright*contour;
        out0=mix(out0,caveSea,left*damp*distanceFade);
        // Specular returns at the eight ceiling openings, under broken rock.
        float gleam=pow(sat(dot(r,sun)),12.)+pow(sat(dot(r,sun)),84.);
        out0+=vec3(.512,.463,.381)*gleam*poolLight(worldP)*(.22+.78*damp);
    }
    if(mode==1)out0=mix(vec3(.107,.211,.241),vec3(.327,.739,.773),.55+.43*shade+.256*wav.x+.17*facets.x);
    // Distance bands are a continuous optical gradient with separate sun glints.
    float glint=pow(sat(dot(normalize(ray.xy),normalize(sun.xy))),4.3);
    float marine=smoothstep(488.,1966.,d);
    float farFog=smoothstep(1780.,6961.,d);
    vec3 distanceSea=mix(vec3(.254,.484,.726),vec3(.421,.651,.813),glint);
    vec3 optical=mix(vec3(.539,.712,.849),vec3(.673,.769,.886),glint);
    float farRipple=roughness(p*vec2(.0053,.01)+vec2(.017,.013)*t)-.5;
    distanceSea+=vec3(.104,.133,.146)*farRipple;
    distanceSea+=vec3(.106,.089,.069)*glint*smoothstep(.632,.851,n);
    distanceSea=mix(distanceSea,optical,farFog);
    float aerial=smoothstep(724.,1754.,d);
    vec3 coastlight=mix(vec3(.492,.632,.774),vec3(.728,.774,.814),glint);
    distanceSea=mix(distanceSea,coastlight,aerial*.491*(1.-farFog));
    distanceSea+=vec3(.033,.034,.042)*(roughness(p*vec2(.0024,.0061)+.31)-.51)*(1.-farFog);
    out0=mix(haze(out0,ray,d*.537,.0),distanceSea,marine);
    color=vec4(out0,d);
}
