in vec2 st;
flat in int mat;
void main(){
    if(mat>=11 && mat<=14 && texture(foliageMap,st).a<.48)discard;
}
