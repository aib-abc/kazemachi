// Local cloud corridors for the alternate camera. These are eroded 3D
// density fields, never a colour card or a film dissolve.
void airspace(inout vec3 col,vec3 ray,float z){
    if(eye.z<55.||mode==1)return;
    float power=smoothstep(55.,112.,eye.z);
    vec3 c=col;
    if(sc==1){
        if(t<14.){
            mistBank(c,ray,z,vec3(-71.,-45.,169.),vec3(68.,71.,28.),.085,t);
            mistBank(c,ray,z,vec3(-12.,-151.,127.),vec3(47.,37.,14.),.048,t);
            mistBank(c,ray,z,vec3(-35.,-238.,146.),vec3(44.,30.,13.),.062,t);
            mistBank(c,ray,z,vec3(106.,-218.,205.),vec3(31.,29.,13.),.074,t);
        }else if(t>54.){
            float a=t-59.;
            mistBank(c,ray,z,vec3(206.,204.,182.),vec3(93.,121.,49.),.051,a);
            mistBank(c,ray,z,vec3(-137.,159.,169.),vec3(47.,64.,35.),.087,a);
            mistBank(c,ray,z,vec3(-53.,29.,113.),vec3(34.,43.,19.),.069,a);
            mistBank(c,ray,z,vec3(37.,8.,143.),vec3(36.,26.,17.),.052,a);
        }
    }else if(sc==2){
        if(t<13.){
            mistBank(c,ray,z,vec3(-123.,127.,153.),vec3(63.,81.,22.),.069,t);
            mistBank(c,ray,z,vec3(-74.,-28.,141.),vec3(38.,59.,13.),.081,t);
            mistBank(c,ray,z,vec3(-151.,-84.,143.),vec3(44.,28.,18.),.089,t);
            mistBank(c,ray,z,vec3(-161.,15.,144.),vec3(66.,49.,27.),.096,t);
        }else if(t>56.){
            mistBank(c,ray,z,vec3(-9.,61.,137.),vec3(26.,37.,16.),.061,t-56.);
        }
    }else if(sc==3){
        if(t<15.){
            mistBank(c,ray,z,vec3(-85.,-108.,169.),vec3(56.,67.,26.),.091,t);
            mistBank(c,ray,z,vec3(81.,-147.,161.),vec3(49.,36.,17.),.077,t);
            mistBank(c,ray,z,vec3(162.,-79.,149.),vec3(49.,39.,26.),.075,t);
        }else if(t>49.){
            float a=t-57.;
            mistBank(c,ray,z,vec3(-23.,361.,207.),vec3(173.,62.,27.),.061,a);
            mistBank(c,ray,z,vec3(-198.,141.,166.),vec3(23.,34.,26.),.079,a);
            mistBank(c,ray,z,vec3(-143.,258.,134.),vec3(55.,31.,19.),.093,a);
        }
    }else if(sc==4){
        if(t<11.){
            mistBank(c,ray,z,vec3(93.,233.,163.),vec3(82.,68.,28.),.064,t);
            mistBank(c,ray,z,vec3(-41.,253.,123.),vec3(33.,49.,21.),.075,t);
            mistBank(c,ray,z,vec3(-143.,228.,142.),vec3(40.,32.,16.),.059,t);
            mistBank(c,ray,z,vec3(-168.,316.,177.),vec3(68.,52.,30.),.122,t);
        }else if(t>51.){
            float a=t-58.;
            mistBank(c,ray,z,vec3(32.,343.,122.),vec3(29.,58.,21.),.093,a);
            mistBank(c,ray,z,vec3(141.,211.,143.),vec3(28.,54.,17.),.072,a);
        }
    }else if(sc==5&&t>47.){
        float a=t-54.;
        mistBank(c,ray,z,vec3(-231.,538.,193.),vec3(107.,83.,38.),.079,a);
        mistBank(c,ray,z,vec3(81.,322.,163.),vec3(121.,81.,49.),.112,a);
        mistBank(c,ray,z,vec3(-17.,481.,137.),vec3(79.,54.,30.),.11,a);
        mistBank(c,ray,z,vec3(-57.,397.,162.),vec3(35.,47.,28.),.079,a);
        mistBank(c,ray,z,vec3(-106.,422.,201.),vec3(32.,44.,17.),.062,a);
        mistBank(c,ray,z,vec3(84.,555.,111.),vec3(47.,28.,14.),.092,a);
    }
    col=mix(col,c,power);
}
