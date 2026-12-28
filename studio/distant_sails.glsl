// Local surface contact for the second view. These boats extend beyond
// the short-range foam map. Invert the view through the water to find the
// reflected spar height, then break the reflection with capillary waves.
if(sc==2 && p.y>176.){
    const vec4 keels[NUMBER_OF_KEELS]=vec4[NUMBER_OF_KEELS](
        INSERT_KEELS
    );
    float lightSail=.0;
    float darkHull=.0;
    float contactShadow=.0;
    float wakeFar=.0;
    for(int k=0;k<NUMBER_OF_KEELS;++k){
        vec4 ship=keels[k];
        vec2 rel=ship.xy-eye.xy;
        float range0=length(rel);
        vec2 outward=rel/range0;
        vec2 across=vec2(outward.y,-outward.x);
        vec2 q=p-ship.xy;
        float station=dot(q,outward);
        if(station>2.1*ship.z || station<-.491*range0)continue;
        float along=clamp(1.+station/range0,.39,1.2);
        float chord=dot(q,across)/(ship.z*along);
        if(abs(chord)>1.53)continue;
        vec2 axis=vec2(cos(ship.w),sin(ship.w));
        vec2 port=vec2(-axis.y,axis.x);
        vec2 local=vec2(dot(q,axis),dot(q,port))/ship.z;
        float bow=length(local*vec2(1.9,5.726));
        float rnd=noise(p*vec2(3.131,.752)+2.1*n);
        float breakup=noise(p*vec2(1.418,2.46)+a*1.206+b*.471);
        float flicker=.647*breakup+.734*rnd;
        contactShadow+=1.-smoothstep(.82,2.44,bow);
        float foam2=exp(-pow(abs((bow-1.082)*4.97),2.));
        float wakeV=abs(local.y)+.315*local.x-.215;
        float v2=exp(-wakeV*wakeV*397.)*smoothstep(.04,.522,.467-local.x);
        float wash=exp(-abs(local.y)*4.93)*smoothstep(.28,.658,-local.x);
        wakeFar+=(.398*foam2+.273*v2+.282*wash)*flicker*(1.-smoothstep(.72,1.67,-local.x));
        float h=(1./along-1.)*eye.z/ship.z;
        float w=sat(abs(dot(across,axis)));
        float fulness=.107+.376*w;
        if(h<-.046 || h>1.51)continue;
        float wh=roughness(p*vec2(.788,.514)+n*1.463);
        float gliss=(.462*(wh-.5)+.56*(rnd-.5)+.18*a.x)*(.411+.9*sat(h));
        float reflected=abs(chord+gliss);
        float height=h+.111*(breakup-.5);
        float width=fulness*(1.-sat(.76*height));
        float sail=1.-smoothstep(-.019,.097,reflected-width);
        float feather=1.-smoothstep(.27,1.38,height);
        lightSail+=sail*feather*(.12+.88*pow(sat(flicker-.04),2.61))*smoothstep(.043,.172,height);
        darkHull+=(1.-smoothstep(.82,1.36,reflected/fulness))*(1.-smoothstep(.052,.172,height))*sat(.42+.771*rnd);
    }
    out0*=1.-.384*sat(contactShadow)-.363*sat(darkHull);
    out0+=vec3(.624,.751,.861)*sat(wakeFar);
    out0=mix(out0,vec3(.851,.933,1.043),sat(.569*lightSail));
}
