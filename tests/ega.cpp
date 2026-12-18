#include "game/rooms/mirador.hpp"
#include <cstdio>
#include <memory>

#define CHECK(x) do{if(!(x)){std::fprintf(stderr,"EGA línea %d: %s\n",__LINE__,#x);return 1;}}while(false)

int main(){
    using namespace lookout;
    constexpr int top=16,width=320,height=200;
    static_assert(Screen::width==width&&Screen::height==height);
    constexpr Color inks[]={
        0xff000000,0xff0000aa,0xff00aa00,0xff00aaaa,0xffaa0000,0xffaa00aa,0xffaa5500,0xffaaaaaa,
        0xff555555,0xff5555ff,0xff55ff55,0xff55ffff,0xffff5555,0xffff55ff,0xffffff55,0xffffffff
    };
    auto game=std::make_unique<Mirador>();
    auto& screen=game->screen;
    CHECK(!screen.ega&&background.width==width&&background.height==144);
    CHECK(foreground.pixels&&foreground.width==width&&foreground.height==background.height);
    CHECK(background.egaPairs&&background.egaPairs[19]==0x01&&background.egaPairs[245]==0x08);
    constexpr Color sentinel=0x12345678;
    std::vector<Color> output(640*200+2,sentinel);
    // Los extremos detectan escrituras fuera del cuadro, y las bandas deben quedar negras.
    auto verify=[&](auto index){
        screen.expandEga(output.data()+1);
        if(output.front()!=sentinel||output.back()!=sentinel)return false;
        for(int y=0;y<height;++y)for(int x=0;x<width;++x){
            int i=y*width+x;
            Byte pair=y<top||y>=top+background.height?0:background.egaPairs[index(i)];
            Color left=inks[y%2?pair&15:pair>>4],right=inks[y%2?pair>>4:pair&15];
            if(output[1+2*i]!=left||output[2+2*i]!=right){
                std::fprintf(stderr,"Par incorrecto en (%d,%d), esperado %02x\n",x,y,int(pair));
                return false;
            }
        }
        return true;
    };
    screen.ega=true;
    screen.background(background,top);
    CHECK(verify([&](int i){return background.pixels[i-top*width];}));

    // Una paleta VGA con índices únicos conserva incluso los colores que comparten RGB.
    std::array<Color,256> indices{};
    for(unsigned i=0;i<indices.size();++i)indices[i]=0xff000000u|i;
    auto reference=std::make_unique<Screen>(indices.data(),foreground,font);
    game->exploreLookout();
    game->click({154,106+top});
    CHECK(!game->hero.path.empty());
    int masked=0,visible=0,steps=0;
    for(int tick=0;tick<200&&!game->hero.path.empty();++tick){
        auto before=game->hero.pos;
        game->step();
        if(game->hero.pos==before)continue;
        ++steps;
        const auto& area=walkmap.areas.at(nearest(walkmap,game->hero.pos).area);
        const auto scale=std::clamp(scene.actorScale(area,game->hero.pos.y),1,255);
        reference->background(background,top);
        game->hero.render(*reference,top,scale,0);
        screen.background(background,top);
        game->hero.render(screen,top,scale,area.depth);
        // Recortar la referencia a mano para no usar dos veces el enmascarado del motor.
        CHECK(verify([&](int i){
            int at=i-top*width;
            Byte bg=background.pixels[at],pixel=Byte(reference->pixels[i]);
            bool covered=area.depth&&foreground.pixels[at];
            if(background.egaPairs[bg]!=background.egaPairs[pixel]){
                if(covered)++masked;
                else ++visible;
            }
            return covered?bg:pixel;
        }));
    }
    CHECK(steps>10&&game->hero.path.empty()&&masked>0&&visible>0);

    // Un cuadro completo incluye el vigía y la hoguera. Cambiar de modo no avanza el guion.
    screen.ega=false;
    screen.palette=indices.data();
    game->draw();
    reference->pixels=screen.pixels;
    screen.palette=palette;
    game->draw();
    std::vector<Color> original(screen.pixels.begin(),screen.pixels.end());
    screen.ega=true;
    game->draw();
    CHECK(verify([&](int i){return Byte(reference->pixels[i]);}));
    screen.ega=false;
    game->draw();
    CHECK(std::equal(original.begin(),original.end(),screen.pixels.begin()));
    std::printf("OK EGA 640x200, %d pasos, %d píxeles ocultos y %d visibles\n",steps,masked,visible);
}
