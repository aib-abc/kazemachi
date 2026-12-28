uniform sampler2D dragonMap;
uniform vec3 contact[4];
in vec3 worldP,worldN,base;
in vec2 st;
in vec4 fx;
flat in int mat;
out vec4 color;
vec3 tile(sampler2D atlas,vec2 q,vec2 cell,float scale){
    vec2 v=.007+fract(q)*.486;
    float footprint=max(length(dFdx(q)),length(dFdy(q)))*636.;
    float mip=clamp(log2(max(.01,footprint))-.31,0.,4.24);
    return textureLod(atlas,cell*.5+v,mip).rgb;
}
vec3 stoneMap(sampler2D lookup,vec3 p,vec3 n,vec2 cell,float size){
    vec3 w=pow(abs(n),vec3(3.6));
    w/=max(.001,w.x+w.y+w.z);
    vec3 d=p/size;
    vec2 warp=noise2(d.xy*1.32+d.z*vec2(.73,.38))-.5;
    d+=vec3(warp,warp.y*.417+warp.x*.371)*.308;
    d+=.064*sin(d.zxy*4.179+d.yzx*2.149);
    vec2 x=d.yz*vec2(1.,-1.)+.089*d.x;
    vec2 y=d.xz*vec2(1.,-1.)+.111*d.y;
    vec2 z=d.xy+.143*d.z;
    vec3 c=tile(lookup,x,cell,1.)*w.x;
    c+=tile(lookup,y,cell,1.)*w.y;
    c+=tile(lookup,z,cell,1.)*w.z;
    vec3 c1=tile(lookup,(p.xy*.379+vec2(.11,.831)*p.z)*.071,cell,1.);
    return mix(c,c1,.188);
}
// Relieve the mineral seams without changing the silhouette of the sculpt.
// The covectors are measured in world metres, so highlights follow the bone
// continuously as the camera enters and leaves each opening.
vec3 relief(vec3 P, vec3 n, float h, float depth){
    vec3 dx=dFdx(P),dy=dFdy(P);
    vec3 a=cross(dy,n),b=cross(n,dx);
    float det=dot(dx,a);
    vec3 g=(dFdx(h)*a+dFdy(h)*b)*sign(det)/max(1.e-12,abs(det));
    g*=min(1.,.459*inversesqrt(max(1.e-10,dot(g,g))));
    float fade=(1.-smoothstep(12.,163.,depth))*smoothstep(.057,.35,abs(dot(n,safeUnit(eye-P))));
    return safeUnit(n-g*fade);
}
vec3 lamina(vec3 cm,vec3 P,inout vec3 n,float depth,float detail,float weave) {
    vec3 axis=vec3(.38,.84,-.371);
    vec2 fold=vec2(dot(P,axis),dot(P,vec3(-.82,.548,.413)));
    float flow=roughness(fold*.641+P.z*.067);
    vec2 uv=vec2(.174*P.x+.231*P.y+.358*P.z,.428*P.z-.061*P.x+.114*P.y);
    uv+=.614*(noise2(uv*.676+.155*flow)-.5)+vec2(.127,-.183)*flow;
    vec3 off=vec3(.727,.913,.621)*weave;
    vec2 tile=vec2(dot(P+off,vec3(.363,-.216,.171)),dot(P,vec3(.217,.633,.382)));
    float mineral=roughness(uv*vec2(1.73,3.694)+.066*tile+.11*flow);
    float edge=roughness(tile*vec2(.674,1.133)+.463*uv);
    float crack=abs(edge-.466-.061*weave);
    float ridge=abs(mineral-.449-.118*flow);
    float channel=1.-smoothstep(.004,.043,crack);
    float slate=(1.-smoothstep(.001,.029,ridge))*(1.-smoothstep(.413,.76,edge));
    float cuts=smoothstep(.35,.67,mineral)*channel;
    float surface=roughness(uv*vec2(7.361,18.63)+tile*1.947-.54*flow);
    float fleck=noise((tile+uv)*37.1+surface*2.68);
    float cavity=smoothstep(.702,.94,fleck)*smoothstep(.572,.758,surface);
    float fresh=1.-smoothstep(12.,92.,depth);
    float pits=cavity*fresh;
    float relief0=.053*(edge-.5)+.072*(mineral-.5)+.018*detail;
    relief0+=.012+fresh*.019*(surface-.5)-.0055*pits-.0081*slate-.014*cuts;
    n=relief(P,n,relief0,depth);
    float open=1.-smoothstep(23.,176.,depth);
    float bands=roughness(uv*vec2(.518,.297)+.357*flow);
    vec3 tone=vec3(.983,.974,.953);
    tone+=vec3(.137,.141,.162)*(mineral-.44)+vec3(.064,.089,.136)*(bands-.512);
    tone*=1.+open*(.116*(surface-.5)+.129*(flow-.462)-.198*cuts-.133*slate-.253*pits);
    float lip=smoothstep(.376,.726,mineral)*smoothstep(.443,.738,flow);
    tone+=vec3(.164,.157,.144)*lip;
    float rim=1.-smoothstep(.43,1.43,P.z+.56*(flow-.5));
    tone=mix(tone,tone*vec3(.615,.738,.773)+vec3(.027,.061,.073),rim*.847);
    float tide=smoothstep(.28,.58,P.z)*(1.-smoothstep(.573,1.87,P.z+.48*edge-.327*surface));
    tone+=vec3(.046,.094,.071)*tide*surface;
    return cm*tone;
}

const vec3 LUMA=vec3(.22,.689,.091);
void main(){
    if(reflection>0&&worldP.z<-.075)discard;
    vec3 delta=eye-worldP;
    float distance=length(delta);
    vec3 view=delta/max(.0001,distance);
    vec3 P=worldP;
    vec3 n=safeUnit(worldN);
    if(dot(view,n)<0.)n=-n;
    vec3 nf=safeUnit(cross(dFdx(P),dFdy(P)));
    if(dot(nf,n)<.0)nf=-nf;
    float air=reflection>0?.0:1.;
    vec3 c=base;
    float metal=.0;
    float transmission=0.;
    float detail=.0;
    vec2 ground=P.xy+.337*P.z;
    bool botanical=mat>=11&&mat<=14;
    bool rock=mat==4||mat==18||mat==28||mat==30;
    bool bone=mat==5;
    if(botanical){
        vec4 a=texture(foliageMap,st);
        if(a.a<.451)discard;
        c*=a.rgb;
        if(mat==13)c*=vec3(.87,.952,.874);
        transmission=.41;
    }else if(mat==1||mat==27){
        vec3 plaster=tile(wallMap,st,vec2(0.,1.),1.);
        detail=dot(plaster,LUMA)-.827;
        c*=plaster*vec3(1.019,1.052,1.1);
    }else if(mat==2){
        vec3 stone=tile(surfaceMap,st,vec2(1.,0.),1.);
        detail=dot(stone,LUMA)-.677;
        c*=stone*vec3(1.,1.041,1.079);
    }else if(mat==3){
        vec3 tile0=tile(surfaceMap,st,vec2(0.),1.);
        c*=tile0*vec3(1.353,1.291,1.254);
        detail=dot(tile0,LUMA)-.411;
    }else if(rock){
        n=safeUnit(mix(n,nf,.177));
        bool grotto=mat==18||mat==30;
        float sizes=mat==4?18.616:11.522;
        vec3 structured=stoneMap(rockMap,P,n,grotto?vec2(1.,0.):vec2(0.),sizes);
        vec3 second=stoneMap(surfaceMap,P.yxz*vec3(.97,.86,.78)+vec3(5.91,1.47,11.97),n.yxz,vec2(0.,1.),26.88);
        vec3 rockmap=mix(second,structured,.668);
        if(grotto)rockmap=mix(second*.841,structured*vec3(1.29,1.154,1.093),.881);
        float field=roughness((P.xy+P.z*vec2(.329,.811))*.434);
        detail=dot(rockmap,LUMA)-.797;
        vec3 hue=mix(vec3(.924,.962,1.054),vec3(1.168,1.127,1.043),smoothstep(.25,.74,field));
        c*=rockmap*hue;
        if(!grotto){
            vec2 ledge=vec2(.181*P.x+.146*P.y,.271*P.z);
            float fold=roughness(ledge*vec2(.684,.469));
            float joint=roughness(vec2(.113*P.x+.091*P.y,.072*P.z)+.084*field);
            float loose=pow(1.-sat(abs(joint-.48)*46.),1.84)*smoothstep(.38,.57,fold);
            float chalk=pow(1.-sat(abs(fold-.571)*31.),2.)*smoothstep(.33,.78,field);
            c*=1.-.151*loose+.116*chalk;
        }
        float faceValue=roughness(ground*.061);
        float remote0=smoothstep(64.,373.,distance);
        float cover=roughness(P.xy*.035+P.z*.041);
        c*=mix(vec3(.767,.811,.863),vec3(1.083,1.049,.968),smoothstep(.257,.674,faceValue));
        c=mix(c,mix(vec3(.361,.467,.366),vec3(.631,.683,.494),faceValue),smoothstep(.45,.664,cover)*.76*remote0*smoothstep(.364,.865,n.z)*smoothstep(14.6,68.,P.z));
        if(mat==18||mat==30){
            float tone=smoothstep(.287,.712,field);
            c*=mix(vec3(.537,.698,.773),vec3(1.13,1.19,1.05),tone)*(mat==30?.84:1.);
            metal=.08;
        }
        if(mat==28)c*=vec3(.67,.783,.836);
        c*=.839+.194*smoothstep(.2,1.83,P.z);
    }else if(bone){
        n=safeUnit(mix(n,nf,.18));
        vec2 q=(P.xy+P.z*vec2(.791,.333))*.172;
        float d=roughness(q);
        vec3 bark=tile(surfaceMap,st,vec2(1.),1.);
        vec3 shell=stoneMap(rockMap,P,n,vec2(1.),9.773);
        vec3 pearl=mix(bark,shell,.573);
        detail=dot(pearl,LUMA)-.883;
        c*=pearl*vec3(1.022,1.031,1.077)*(.886+.189*d);
        float veins=1.-smoothstep(.0,.082,abs(sin(3.7*P.z+4.2*d+.37*P.x)));
        c*=1.-.053*veins*(1.-smoothstep(.15,.68,d));
        c=lamina(c,P,n,distance,detail,d);
        transmission=.051;
    }else if(mat==6){
        vec3 wood=tile(wallMap,st,vec2(1.),1.);
        c*=wood*vec3(1.173,1.183,1.247);
        detail=dot(wood,LUMA)-.392;
    }else if(mat==7||mat==8){
        vec3 town=tile(wallMap,st,vec2(mat==7?0.:1.,.0),1.);
        detail=dot(town,LUMA)-.615;
        c*=town*vec3(1.061,1.069,1.114);
    }else if(mat==9||mat==10||mat==19){
        metal=mat==9?.21:(mat==19?.523:.61);
    }else if(mat==15){
        float s=roughness(ground*.396);
        float r=roughness(ground*2.113);
        vec3 shrub=mix(vec3(.117,.241,.157),vec3(.524,.55,.214),smoothstep(.219,.747,s));
        vec3 coppice=stoneMap(rockMap,P,n,vec2(.0,1.),19.73);
        float meadow=roughness(ground*.028);
        c*=mix(shrub,coppice*vec3(1.136,1.019,1.25),.67)*(.793+.482*r)*(.711+.512*meadow);
        detail=s+r*.51-.764;
        n=safeUnit(mix(n,nf,.062));
    }else if(mat==16||mat==17){
        float f=dot(st,vec2(17.19,1.27))+.212*sin(5.79*st.x+t)+.106*P.z;
        float crease=.5+.5*cos(6.283*f);
        float weave=.5+.5*cos(6.283*st.y*29.);
        float fresh=mat==16?.913:.978;
        c*=vec3(1.,.987,.962)*fresh*(.929+crease*.046+weave*.022);
        transmission=.571;
    }else if(mat==20){c*=.91;}
    else if(mat==22){
        float u=st.x,v=st.y;
        float a=v*(.851+.132*sin(u*4.31))+.052*sin(11.71*u+v)+.027*sin(21.*u+v*4.13)+.012*sin(47.*u);
        float veins=exp(-abs(sin(a*17.63))*13.);
        float filaments=exp(-abs(sin((a+.031*sin(8.*u+v*2.))*93.))*8.);
        float web=roughness(vec2(a*11.77,18.2*u));
        float dryline=smoothstep(.82,1.,u);
        c*=vec3(1.116,1.017,.979)*(.908+.204*sin(pi*v)-.147*veins-.068*filaments+.117*(web-.5));
        vec3 veinskin=tile(dragonMap,vec2(.016+.956*u,.023+v*.951),vec2(1.,0.),1.);
        c*=mix(vec3(1.),veinskin*vec3(1.133,1.765,2.491),.636);
        c*=1.-.198*dryline;
        // Radial, branching capillaries stay on the tensioned hide.
        float root=smoothstep(.027,.311,u);
        float chord=sin(pi*sat(v));
        float strain=sin(5.817*u+8.151*v)+.49*sin(15.511*u+36.91*v);
        float path=7.82*pow(max(.0,u),.876)*(.191+v)+.127*strain+.042*sin(28.11*u-2.56*v);
        float around=abs(fract(path)-.5);
        float thin=1.-smoothstep(.007,.036+min(.064,.411*fwidth(path)),around);
        float twigs=pow(sat(1.-abs(sin(path*11.16+2.47*strain+15.72*u))*6.),2.);
        float pores=roughness(vec2(a*55.33,23.515*u+.77*sin(a*17.11)));
        float group=smoothstep(.21,.71,web);
        float cord=(thin*.314+twigs*.152)*root*group*smoothstep(.012,.284,chord);
        cord*=1.-smoothstep(.061,.246,fwidth(path));
        float width=(.62+chord*.58)*(.84+root*.16);
        c*=vec3(1.023,.996,.963)*mix(1.,width,.451)*(1.081-.148*veins-.056*filaments+.221*(web-.5)+.174*(pores-.5)-cord);
        transmission=.437;metal=.113;
    }else if(mat==25){
        vec2 row=st*vec2(11.,13.85);
        row.x+=mod(floor(row.y),2.)*.5;
        float plate=1.-smoothstep(.363,.51,length(fract(row)-.5));
        float s=roughness(st*39.);
        vec3 scales=tile(dragonMap,st,vec2(.0,.0),1.);
        float ridges=clamp(dot(scales,LUMA)*2.31,.37,2.24);
        c*=.648+s*.221+.078*plate+.442*ridges;
        c=mix(c,c*scales*vec3(1.83,2.814,3.67),.243);
        metal=.32;
    }else if(mat==31||mat==32){
        vec3 detail0=tile(dragonMap,st,vec2(mat==31?.0:1.,1.),1.);
        c*=mix(vec3(1.),detail0*vec3(1.213,1.449,1.73),.68);
        metal=mat==31?.359:.147;
    }else if(mat==26)transmission=.47;
    else if(mat==29)c*=vec3(.311,.336,.357);
    float sunlit=dot(n,sun);
    float side=abs(dot(view,n));
    float litFactor=shadow(P+n*(distance<70.?.021:.057),sunlit);
    float altitude=max(.0,P.z);
    float tintSun=sat(dot(-view,sun));
    float bounce=sat(1.-n.z);
    float normalL=sat(.13+.91*sunlit);
    float dusk=1.-smoothstep(-.11,.174,sunlit);
    float illum=(.26+.78*normalL)*(1.-dusk*.96);
    vec3 env=mix(vec3(.413,.458,.521),vec3(.614,.708,.812),sat(.38+.63*n.z));
    env+=bounce*vec3(.067,.06,.062)*(.81-.37*sunlit);
    if(sc==5){
        float tunnel=1.-smoothstep(94.,130.,P.y);
        env*=mix(vec3(1.),vec3(.398,.579,.741),tunnel);
    }
    float skyAccess=ambientLight(P,n);
    float facing=sat(.55+.44*n.z);
    float shaped=.457+.574*skyAccess;
    env*=vec3(.874,.907,.974)*shaped;
    if(sc!=5)env+=vec3(.065,.036,.011)*skyAccess*bounce;
    if(sc==3||sc==4){
        float street=1.-smoothstep(63.,99.,P.y);
        street*=1.-smoothstep(18.,52.,abs(P.x-(sc==4?12.:0.)));
        env*=1.-street*(.167+.176*(1.-skyAccess));
    }
    vec3 light=env+litFactor*vec3(.835,.709,.524)*illum;
    light*=.888+.132*skyAccess;
    if(sc==5 && P.y<138.){
        float dp=poolLight(P);
        vec3 trans=vec3(.389,.527,.657)+vec3(.853,.615,.223)*dp;
        light+=trans*(.074+.301*dp)*(.51+.49*sat(dot(n,sun)));
    }
    float texval=dot(c,LUMA);
    vec3 occl=c*(.992+.073*clamp(detail*2.71,-.71,.81));
    vec3 col=occl*light;
    if(botanical){
        col=c*(.456+.241*skyAccess+.464*litFactor)+vec3(.035,.061,.083)*(1.-litFactor);
        col+=c*.18*tintSun;
    }else{
        col+=transmission*c*vec3(.823,.687,.51)*litFactor*sat(-sunlit+.11);
        col+=vec3(.043,.073,.091)*(1.-litFactor*.78)*sat(.82-.79*texval);
    }
    // Shallow sea bounces turquoise into the shaded side of light stone.
    if(P.z<18.&&P.z>-.2 && (rock||bone||mat==2||mat==1)){
        float water=1.-smoothstep(.0,17.,P.z);
        if(sc==3 || sc==4)water*=smoothstep(75.,90.,P.y);
        float rays=caustics((P.xy*1.311+P.z*vec2(.37,1.311))*.574,t*.973);
        col+=vec3(.056,.244,.239)*(.234+rays)*water*(.34+.66*bounce);
        if(sc==5){
            float glow=poolLight(P);
            col-=vec3(.034,.181,.166)*rays*water;
            col+=vec3(.022,.067,.118)*rays*water*(.28+.714*glow);
            col+=vec3(.081,.072,.026)*water*glow;
        }
    }
    if(metal>.0){
        vec3 h=normalize(view+sun);
        float s2=pow(max(.0,dot(n,h)),mat==19?98.:33.);
        float fresnel=pow(1.-sat(side),3.);
        col+=metal*(vec3(1.,.841,.616)*s2*litFactor+vec3(.193,.33,.476)*fresnel);
    }
    if(bone){
        float upBounce=sat(-n.z+.15);
        vec3 alabaster=vec3(.986,.831,.659);
        col+=c*(alabaster*.216*upBounce+vec3(.091,.073,.035))*sat(1.-.714*litFactor*illum)*(.29+.71*skyAccess);
        if(sc==1){
            float seaLight=sat(.17+dot(n,vec3(.28,-.56,-.756)));
            vec3 warm=vec3(1.,.863,.667);
            col+=c*warm*seaLight*(.173+.193*upBounce)*(.276+.724*skyAccess);
        }
    }
    if(mat==16){
        vec3 linenLight=c*vec3(1.,.976,.957)*(.192+.163*abs(sunlit)+.13*sat(n.z));
        col+=linenLight*(1.-.76*illum*litFactor);
    }
    if(sc==5 && (mat==18||mat==30)){
        float edge=exp(-.00534*(P.y-102.)*(P.y-102.));
        float sunward=sat(.16+dot(n,vec3(.827,.493,.27)));
        float facing=sat(.19+.81*dot(n,vec3(.491,.804,.335)));
        float west=1.-smoothstep(-7.,7.,P.x);
        float seam=roughness(P.xy*.351+P.z*vec2(.156,.317));
        float h=1.-smoothstep(5.,29.,P.z);
        float gain=.53+seam*.563+clamp(detail+.38,-.23,.375);
        float edgeLit=pow(sunward,1.61)*(.36+.64*litFactor)+.52*facing+.079;
        vec3 chalk=mix(vec3(.861,.486,.219),vec3(1.37,1.097,.827),.83*h+.13*poolLight(P));
        col+=chalk*edge*edgeLit*(.227+.876*west)*gain*(.54+.59*h);
        col+=vec3(.236,.147,.081)*edge*h*pow(1.-side,3.);
    }
    if((sc==3 || sc==4) && abs(P.x)<5. && P.y>36. && P.y<91. && (mat==1 || mat==2 || mat==27)){
        float stepShade=.0;
        for(int j=0;j<4;j++){
            vec3 d=(P-contact[j])*vec3(5.56,3.96,8.91);
            float k=dot(d,d);
            stepShade+=.471*exp(-k)+.135*exp(-k*.163);
        }
        col*=1.-min(.67,stepShade);
    }
    if(mat==34)col=base*(.48+.47*litFactor+.136*n.z)+vec3(.034,.118,.129);
    if(mat==35)col=base*(.53+1.589*poolLight(P)+.34*litFactor);
    if(mat==33){
        float weave=roughness(vec2(st.x*41.9,st.y*32.1));
        col*=.918+.147*weave;
        col+=vec3(1.,.816,.598)*pow(1.-sat(side),3.)*(.074+.184*tintSun)*(.31+.69*litFactor);
    }
    if(mat==24){
        float spray=caustics(P.xy*4.21+vec2(.621,.917)*P.z*3.2,t*1.761);
        float glimmer=pow(sat(dot(n,normalize(view+sun))),14.);
        float rain=roughness(P.xy*6.+vec2(2.473,1.073)*(P.z+1.83*t));
        col=mix(col,base*(.976+.23*spray+.21*rain),.512);
        col+=vec3(.613,.794,.826)*(.344*spray+.458*glimmer+.456*smoothstep(.46,.851,rain));
    }
    if(mat==26)col=mix(col,c*vec3(1.27,1.124,1.078),.471+.23*abs(sunlit));
    if(mat==10 && sc==1 && P.y>219. && P.y<228. && P.z>54.){
        float v=roughness(st*vec2(81.,38.)+3.477);
        float patina=smoothstep(.721,.827,v);
        vec3 bronze=mix(c,vec3(.21,.462,.394),patina*.927);
        float h=sat(dot(n,normalize(view+vec3(.63,-.762,.41))));
        float gleam=pow(h,53.)*.42+.126*pow(h,7.);
        col=mix(col,bronze*(.493+1.03*sat(dot(n,vec3(.637,-.791,-.143)))+.642*illum*litFactor),.617);
        col+=vec3(1.,.864,.592)*(.053+gleam+pow(1.-sat(side),4.)*.234);
        col*=.861+.228*v;
    }
    if(mat==21)col=base*1.749;
    if(mat==22)col+=vec3(1.,.529,.239)*(.106+.179*abs(sunlit))*sin(st.y*pi)*st.x;
    col+=vec3(.014,.019,.031)*pow(1.-sat(side),3.);
    if(mat==25 || mat==22 || mat==31 || mat==32){
        if(mat!=22)col+=base*vec3(.31,.236,.173)*(.479+.531*sat(-n.z));
        if(mat==22)col+=vec3(1.,.434,.134)*(.027+.054*sat(-sunlit))*sin(pi*st.x);
        float rim=pow(1.-sat(side),3.1);
        col+=vec3(.198,.159,.091)*rim;
        col*=.919+.098*litFactor;
        // Warm thin-film transmission and a narrow rim from the sun.
        float shield=sat(dot(sun,-view));
        float nearDragon=1.-smoothstep(23.,96.,distance);
        float angular=pow(sat(.28+.72*shield),2.7);
        float crown=pow(sat(dot(safeUnit(sun+view),n)),16.);
        if(mat==22){
            float gap=smoothstep(.0,.538,sin(pi*sat(st.y)));
            float mid=sin(pi*sat(st.x));
            float tint=roughness(st*vec2(18.1,14.71)+vec2(3.212,1.726));
            vec3 amber=vec3(.946,.404,.067);
            col+=amber*(.081+.203*angular)*(tint+.07)*gap*mid;
            col+=vec3(.347,.223,.137)*rim*(.233+.767*shield);
            col*=vec3(1.04,.969,.933)*(.898+.124*gap+.086*tint);
        }else{
            float scute=roughness(st*22.4);
            col*=mix(vec3(1.),vec3(.983,.933,.903)*(.891+.168*scute),nearDragon);
            col*=mix(1.,.905+.171*smoothstep(.144,.678,dot(col,LUMA)),nearDragon);
            col+=vec3(.368,.247,.101)*(crown*(.214+.786*litFactor)+.143*rim)*(.417+.816*scute);
            if(mat==32)col+=vec3(.27,.228,.142)*(.243+.472*litFactor+.28*rim);
        }
    }
    if(mode==1){
        col=(.37+litFactor*.38*normalL+.19*sat(.5+.51*n.z))*mix(vec3(.748,.831,.877),vec3(1.,.848,.647),bone?.82:.354);
        if(botanical)col*=.79;
    }
    if((mat==4||mat==15)&&distance>315.){
        float outer=smoothstep(315.,1283.,distance);
        // Layered, wind-cut highlights follow the silhouette of the actual ridge.
        vec2 place=(P.xy+vec2(.761,.287)*P.z)*.0128;
        float face=.497+.407*dot(n,vec3(-.751,-.332,.584));
        float field=roughness(place);
        float salt=1.-smoothstep(.473,3.421,P.z);
        float ledge=smoothstep(.447,.767,.47*face+.74*field);
        float shadeH=smoothstep(.034,.974,face);
        col*=mix(vec3(1.),vec3(.861,.91,.968)+vec3(.479,.421,.352)*shadeH*ledge,outer);
        col+=vec3(.234,.201,.14)*outer*(.084+.916*shadeH)*ledge;
        if(mat==4)col=mix(col,vec3(.895,.966,.959),salt*outer*.803);
    }
    col=haze(col,-view,distance,altitude);
    color=vec4(max(col,vec3(.0)),distance);
}
