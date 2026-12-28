// Diffuse returns from the reflecting houses across the narrow street.
// Doors in the foreground supply negative fill. Lighting is evaluated on
// the actual surfaces in world space, including the reverse mirror view.
if(sc==3 || sc==4){
    float through=P.y-eye.y;
    float courtyard=smoothstep(2.22,6.61,through)*(1.-smoothstep(57.,93.,P.y));
    float porch=smoothstep(2.43,3.87,through)*(1.-smoothstep(3.,15.,through));
    float plasterShade=roughness(P.xy*.213+P.z*vec2(.234,.117));
    float beam=smoothstep(.094,.72,.56+.36*sin(through*1.33+.53*P.z+1.26*plasterShade));
    float along=smoothstep(1.16,2.52,abs(P.x))*(1.-smoothstep(4.,15.,abs(P.x)));
    float eyeSide=smoothstep(-.87,1.62,P.x);
    float exposed=(sc==3?eyeSide:.37+.44*eyeSide);
    float turn=sat(.537+.431*dot(n,vec3(-sign(P.x),-.671,.911)));
    float roof=(mat==3||mat==6)?.41:1.;
    float hall=sat(.142+.431*skyAccess+.453*turn);
    float doorway=smoothstep(9.,22.,through);
    float corner=along*(.425*porch+.91*courtyard)*(.407+.593*exposed);
    float scatter=(.479+.516*beam)*(.463+.537*hall);
    vec3 limestone=vec3(1.,.787,.589);
    vec3 slate=vec3(.037,.026,.013);
    if(!botanical && !rock && !bone && mat!=16 && mat!=17){
        vec3 originalCol=col;
        col+=roof*(limestone*c*scatter+slate)*corner*(1.-.79*litFactor*illum);
        col+=courtyard*(.34+.44*hall)*vec3(.449,.327,.193)*occl*(.61+.334*doorway);
        col+=porch*occl*vec3(.086,.042,.014);
        col+=courtyard*vec3(.45,.362,.259)*occl*max(.0,n.z)*(.46+.49*sat(beam));
        float lift=(sc==3?.862:1.057)*(1.-.493*litFactor*illum);
        float onRoad=sat(.34+.833*n.z)*smoothstep(.4,2.04,through);
        if(sc==3)lift*=1.-.684*onRoad;
        if(sc==4)lift*=1.-.481*onRoad;
        if(sc==4)lift+=.171*eyeSide*(1.-onRoad);
        col=mix(originalCol,col,lift);
        if(mat==2 || mat==1 || mat==27)col*=1.+(plasterShade-.5)*.188;
    }
    if(mat==16 || mat==17){
        float sunwing=smoothstep(3.4,5.3,through)*(1.-smoothstep(6.,33.,through));
        col+=c*vec3(.347,.351,.358)*sunwing*(.663+.392*turn);
    }
    if(mat==13 || mat==14 || mat==11 || mat==12){
        float warm=smoothstep(.022,.163,c.r-c.g+.3*(c.b-c.g));
        col=mix(col,col*vec3(1.276,1.17,1.299)+vec3(.062,.011,.046)*hall,warm);
        if(sc==3){
            float gate=smoothstep(1.,3.6,-P.x)*smoothstep(34.,38.,P.z);
            float blush=roughness(P.xy*1.313+P.z*vec2(.617,2.741));
            float bloom=gate*smoothstep(.437,.63,blush);
            col=mix(col,col.bgr*vec3(2.131,.491,1.67)+vec3(.136,.0,.127),.672*bloom*(1.-warm));
        }
    }
    if(bone && sc==4){
        col*=vec3(.927,.942,.978)*(.877+.189*sat(n.x-n.y));
        col+=detail*.094;
    }
}
if(sc==1){
    if(bone){
        vec2 axis=vec2(P.x+.46*P.z,.49*P.z+.7*P.y);
        float delam=roughness(axis*.343);
        float seams=exp(-abs(sin(axis.y*1.289+4.681*delam))*6.77);
        float chalk=noise(axis*12.57+3.11*delam);
        col*=vec3(.996,.981,.958)*(.912+.173*delam-.081*seams+.022*(chalk-.5));
        col*=.918+.112*sat(-n.z+.46*n.x+.236);
        // The limestone arcade receives amber reflected sun from the pale
        // east cliff and cool sky on the underside of the costal plates.
        float facesSea=sat(-n.y+.217);
        float soffit=smoothstep(-.357,.794,-n.z+.713*n.x+.382*n.y+.104*delam);
        float outer=sat(.516+.382*facesSea+.117*skyAccess);
        float crevice=smoothstep(.017,.574,skyAccess);
        float lip=1.-smoothstep(.07,.749,n.z);
        float lamp=soffit*lip*(.272+.728*crevice);
        vec3 cool=mix(vec3(.409,.525,.634),vec3(.752,.797,.841),sat(.079+litFactor*illum));
        vec3 glaze=mix(cool,vec3(1.024,1.043,1.067),smoothstep(.033,.862,soffit+.109*n.x));
        glaze=mix(glaze,vec3(1.),smoothstep(.542,.897,n.z)*.79);
        col*=mix(vec3(1.),glaze,outer);
        col+=c*vec3(.193,.162,.125)*lamp*(1.-.513*litFactor*illum);
        float satin=roughness(P.xy*.103+vec2(-.841,.32)*P.z);
        col*=.941+.111*satin;

    }
    if(distance<5. && mat==6)col*=vec3(.694,.741,.801);
}
// Sun-bleached caps, fired clay and the soft moss on shaded courses.
// Keep the variation in metric surface coordinates, including aerial views.
if(mat==3){
    vec2 roofUV=P.xy+vec2(.656,.193)*P.z;
    float iron=roughness(roofUV*.468);
    float salt=roughness(roofUV*1.77+2.18*iron);
    float wear=smoothstep(.527,.679,salt*.628+iron*.316+.063*detail);
    float age=roughness(roofUV*.088+P.z*.27);
    vec3 enamel=mix(vec3(.644,.717,.775),vec3(1.078,1.047,.986),smoothstep(.248,.783,.62*iron+.38*age));
    col*=mix(enamel,vec3(.928,.896,.863),.453);
    col*=mix(vec3(.864,.915,1.008),vec3(1.06,1.061,.997),smoothstep(.274,.671,salt));
    col+=vec3(.034,.026,.014)*wear*litFactor;
}
if(sc==2){
    if(mat==3)col*=vec3(1.058,.958,.858)*(.962+.302*n.x);
    if(bone){
        float pitting=roughness(P.xy*.68+P.z*.234);
        float oil=.938+.104*pitting+.069*dot(n,vec3(.384,-.942,.07));
        float saltCrust=smoothstep(.14,4.47,P.z);
        float boneShade=1.-smoothstep(-.624,.493,n.x+.316*n.z);
        vec3 blueShadow=vec3(.612,.701,.862);
        float basin=smoothstep(-12.,-.6,P.y)*(1.-smoothstep(214.,247.,P.y));
        float lateral=smoothstep(-27.,11.,P.x+.029*P.y);
        float spool=.051*sin(P.x*1.213+2.38*pitting+P.y*.36);
        float cold=sat(.412*boneShade+.212*(1.-lateral)+.218*(1.-litFactor*illum)+.121*(1.-saltCrust)+spool);
        col*=vec3(1.035,1.008,.968)*oil*mix(vec3(1.045,1.032,1.),blueShadow,cold*(.64+.36*basin));
        col+=c*vec3(.072,.033,.012)*smoothstep(.35,.86,n.x+.15*n.z)*saltCrust;
    }
    if(mat==4 && P.z<60.)col+=c*vec3(.202,.153,.077)*smoothstep(.296,.886,n.x);
}
if(sc==5){
    if(mat==18||mat==30||rock){
        vec2 cleft=vec2(P.x+.671*P.z,P.y-.44*P.z);
        float fracture=roughness(cleft*1.166+P.z*1.217);
        float crack=roughness(cleft*vec2(.627,1.21)+fracture*.665);
        float grit=roughness(cleft*4.441+.566*P.z);
        float fault=1.-smoothstep(.011,.104,abs(crack-.479));
        float pocket=smoothstep(.614,.847,.45*grit+.674*fracture);
        float cold=(1.-smoothstep(98.,153.,P.y));
        float eroded=.987+(grit-.5)*.298+(fracture-.5)*.389-fault*.167-.381*pocket;
        col*=mix(vec3(1.04,1.038,1.03),vec3(.792,.924,1.033),cold)*eroded;
        float chalk=smoothstep(.561,.748,crack)*(.75+.25*fracture);
        col+=vec3(.038,.054,.084)*chalk*cold*(.23+.92*sat(n.z-.171*n.x));
    }
    if(mat==22||mat==25||mat==31||mat==32)col*=vec3(.872,.803,.751);
}

// The open hemisphere and the sunlit fraction of a secondary hit were
// integrated on the actual faces. Interpolate linearly in irradiance.
vec4 reflectedArc=dot(view,worldN)<0.?innerArc:fx;
if((bone||rock) && reflectedArc.w>=4.999 && reflectedArc.w<=6.001){
    float openFace=sat(reflectedArc.x);
    float skyCone=sat(reflectedArc.y);
    float secondary=reflectedArc.z*reflectedArc.z;
    float seaward=(reflectedArc.w-5.)*(reflectedArc.w-5.);
    float shadowSoft=sat(1.-litFactor*illum);
    float gap=smoothstep(.137,.949,openFace);
    float faint=sat(.056+.831*secondary+.19*seaward);
    col*=mix(vec3(.546,.624,.716),vec3(1.008,1.008,1.003),.98*gap+.02*faint);
    if(bone){
        float facingSun=smoothstep(.141,.697,skyCone);
        col*=.869+.131*max(facingSun,.86*litFactor*illum);
        col+=c*(vec3(.396,.31,.213)*secondary+vec3(.074,.156,.183)*seaward)*(.66+.34*gap);
    }else{
        col*=.942+.058*sat(skyCone*2.);
        col+=c*vec3(.337,.258,.197)*secondary*(.57+.43*shadowSoft);
        col+=vec3(.036,.142,.174)*seaward*gap*(.263+.737*shadowSoft);
    }
    if(sc==5){
        float inlet=smoothstep(38.,67.,P.y)*(1.-smoothstep(108.,144.,P.y));
        float inside=1.-smoothstep(86.,139.,P.y);
        float left=1.-smoothstep(-8.47,4.,P.x);
        float faceGlow=pow(sat(.4+.53*n.x+.383*n.y-.292*n.z),2.);
        float door=smoothstep(79.,99.3,P.y);
        float foot=1.-smoothstep(2.,23.,P.z);
        vec2 strata=vec2(.37*P.x+.74*P.y+.42*P.z,.91*P.z-.2*P.y-.413*P.x);
        float flow=roughness(strata*1.614);
        float grain=roughness(strata*4.783+flow*.693);
        float seam=abs(roughness(strata*vec2(.779,1.453)+.447*grain)-.467);
        float bedding=smoothstep(.003,.065,seam)*(.715+.368*grain);
        float sheen=pow(sat(1.-side),2.);
        float stratum=smoothstep(.358,.787,grain*1.131-.071*flow);
        float erosion=mix(.571+.492*bedding,1.028,gap*.231+.24*skyCone);
        float warm=inlet*left*(.051+door*.67+.571*seaward)*(.173+.827*faceGlow)*(.394+.581*skyCone+.491*gap);
        float ridge=inlet*(.311*grain+.787*flow)*(.091+.236*sheen+.47*seaward);
        vec3 under=vec3(.028,.115,.172)*(.7+.9*stratum)*(.4+.61*openFace)*inside;
        float edge=gap*(.09+.91*stratum)*sat(.22+.641*n.z+.367*n.y);
        float high=smoothstep(4.,33.,P.z);
        col=mix(col,col*vec3(1.074,1.06,.93)*erosion,inside);
        col+=under*(.141+.92*edge+.78*ridge*inlet);
        col+=vec3(.123,.227,.279)*inlet*(.48+.52*high)*edge*(.24+.81*seaward);
        col+=vec3(.279,.182,.064)*warm*(.58+foot*.893);
        col+=vec3(.649,.384,.126)*warm*sheen*(.45+.55*foot);
        float sm=1.-smoothstep(.16,.82,skyCone);
        col*=mix(vec3(1.),vec3(1.15,1.013,.872),sat(.643*warm+inlet*left*sm*.319));
        float salt=pow(sat(.019+stratum),2.)*sat(.362+sheen);
        col+=vec3(.103,.146,.17)*edge*(.073+.42*inside)*salt;
        // West scarp carries a thin reflected edge from the sky at the exit.
        float pier=smoothstep(134.,159.,P.y)*(1.-smoothstep(227.,332.,P.y));
        float chalkFace=pier*(.581+.42*left)*(.36+.748*gap)*sat(.526+.691*n.x-.145*n.z);
        col+=vec3(.181,.189,.202)*chalkFace*(.539+.608*stratum)*(.71+.29*shadowSoft);
    }
}

