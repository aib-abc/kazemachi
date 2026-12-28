// The sea has different bathymetry in the still sets. Colour the
// sand, shoal edge and outer drop-off independently in world coordinates.
if(sc==1){
    float cobalt=smoothstep(.011,.181,out0.b-out0.g);
    float glint=smoothstep(.462,.789,out0.r);
    float crest=pow(sat(.38+.67*wav.x-.59*facets.y+.417*large),2.73);
    float veins=smoothstep(.125,.399,.632*net+.471*pearl);
    float bay=1.-smoothstep(42.,386.,d);
    float blue=smoothstep(19.,133.,land+.1*d);
    float shelter=bay*(1.-.784*smoothstep(19.,97.,eye.z));
    vec3 deepReturn=out0;
    out0*=mix(vec3(.762,.854,.895),vec3(.979,.986,1.013),glint);
    out0=mix(out0,out0*vec3(.583,.884,.782),cobalt*.767);
    out0+=vec3(.105,.221,.201)*(1.-glint)*lowcam*(.12+.914*veins)*crest;
    out0+=vec3(.076,.042,.014)*glint*crest;
    vec3 channel=mix(deepReturn,deepReturn*vec3(.731,.919,1.008)+vec3(.002,.0,.018),blue);
    out0=mix(channel,out0,shelter);
    out0+=vec3(.009,.044,.039)*smoothstep(.17,.85,wr)*lowcam*(1.-glint);

}
if(sc==2){
    float abyss=smoothstep(-18.,26.,p.x+wr*4.31+n*1.14-.053*p.y);
    float outer=smoothstep(112.,265.,p.y+17.*large);
    float west=smoothstep(-162.,-28.,p.y);
    float zone=sat(abyss+.823*outer);
    float mist=smoothstep(423.,1018.,d);
    float light=smoothstep(.273,.818,wr)*.71+.29*noise2(p*vec2(.137,.228)).x;
    vec3 cobalt=mix(vec3(.019,.147,.213),vec3(.038,.329,.422),smoothstep(.286,.77,.737*large+.31*light));
    vec3 azure=mix(vec3(.138,.32,.515),vec3(.156,.428,.667),light);
    vec3 sea=mix(cobalt,azure,outer);
    float glint=smoothstep(.397,.91,out0.r);
    out0=mix(out0,out0*(.41+.361*glint)+sea*(.581-.36*glint),zone*(1.-mist)*west);
    out0*=1.-.156*(1.-glint)*zone*(1.-mist);
    out0+=vec3(.213,.168,.096)*pow(sat(n),12.)*zone;
}
if(sc==3||sc==4||sc==5){
    // Diffraction from the sailboat's sun path. Position is measured from
    // its bearing, the sparkle itself follows the wind and ripple normals.
    float axis=sc==3?.032:(sc==4?.047:.0195);
    float dy=max(.1,p.y-eye.y);
    float bearing=(p.x-eye.x)/dy;
    float band=(bearing-axis)/(.014+.008*wr);
    float distance0=(sc==5?258.:(sc==3?185.:296.));
    float fall=exp(-pow(abs((dy-distance0)*(sc==3?.017:.0104)),2.));
    float spark=pow(sat(noise(p*vec2(1.786,3.512)+3.141*facets+1.783*wr)),5.);
    float plane=smoothstep(43.,191.,dy)*(1.-smoothstep(583.,1301.,dy));
    float flag=exp(-band*band*.685)*fall;
    float wavelet=noise(p*vec2(.539,.672)+facets*1.186);
    float ripple=sat(.318+.63*facets.y+.801*wavelet);
    float streak=smoothstep(.482,.929,.655*wavelet+.416*n+.229*facets.y);
    vec3 darkWater=mix(vec3(.048,.289,.456),vec3(.096,.38,.54),smoothstep(.25,.72,large));
    if(sc!=5)out0=mix(out0,out0*.679+darkWater*.331,plane);
    out0+=vec3(.956,.98,1.02)*(.332*streak+.581*spark+.045)*flag*ripple;
    if(sc==5){
        float pool=smoothstep(96.,158.,p.y)*(1.-smoothstep(357.,474.,p.y));
        float outer=smoothstep(106.,254.,p.y);
        float dotSun=pow(sat(.46*ripple+.488*wr+.37*streak+.113),4.);
        float shore=smoothstep(2.,13.,land);
        float clean=smoothstep(.17,.63,out0.r);
        out0=mix(out0,out0*.441+darkWater*.54,outer*(1.-smoothstep(554.,1317.,p.y)));
        out0+=vec3(1.231,1.131,.996)*spark*pool*shore*(.63+1.23*dotSun);
        float dark=1.-smoothstep(85.,111.,p.y);
        float sunline=pow(sat(dot(r,normalize(vec3(-.136,.987,.166)))),40.);
        float lightning=pow(sat(.33+.327*wav.y+.47*n+.44*wr),3.4);
        float gold=exp(-pow(abs((p.x+3.81)/5.417),2.))*exp(-pow(abs((p.y-90.)/13.),2.));
        float glint=smoothstep(.21,.95,out0.r);
        out0*=mix(vec3(.666,.859,.989),vec3(1.071,.919,.814),glint);
        out0+=vec3(.762,.336,.039)*gold*(.211+.817*sunline+.39*glint)*(.667+.387*streak);
        out0+=vec3(.572,.814,.981)*dark*pow(sat(dot(r,normalize(vec3(.516,.847,.261)))),18.)*lightning;
        out0+=vec3(.712,.931,1.034)*dark*(.113*wavelet+.46*streak)*pow(sat(.73+.134*facets.y+.397*wav.x-.06*wr),3.);
        out0+=vec3(.481,.214,.036)*dark*sunline*lightning;
    }
}
