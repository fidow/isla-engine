// Compilar con el recursos.hpp de tests/animaciones.py --cxx.
#include "game/prueba_salas.hpp"
#include <cstdio>
#include <memory>

int main(){
    using namespace lookout::workshop;
    auto preview=std::make_unique<Preview>();
    auto entry=std::find_if(rooms.begin(),rooms.end(),[](auto& r){return r.first.ends_with(U" Escenario");});
    if(entry==rooms.end())return 1;
    const int room=int(entry-rooms.begin());
    preview->open(room);
    const auto& cast=actors.at(room);
    if(cast.size()!=3||cast[0].action!=161||cast[0].pos!=isla::Point{160,120}
       ||cast[0].costume!=cast[1].costume||cast[0].costume!=cast[2].costume)return 2;
    const auto& suit=*cast[0].costume;
    auto reference=std::make_unique<Preview>();
    reference->open(room);
    preview->hero.pos=reference->hero.pos={50,100};
    for(int tick=0;tick<=10;++tick){
        if(preview->ticks!=tick)return 3;
        preview->draw();
        auto& screen=reference->screen;
        auto& scene=reference->room();
        screen.palette=scene.colors;screen.mask=scene.mask;screen.background(scene.background,0);
        // Acción 161 sustituye la capa inferior. Las otras dos proceden de la base.
        int first=tick>=5&&tick<10?12:7;
        for(int frame:{first,1,2})screen.draw(suit.atlas,suit.cells.at(frame),{160,120},false,255,0,0);
        int ink=0;
        for(int y=42;y<140;++y)for(int x=116;x<206;++x){
            int pos=y*320+x;
            if(preview->screen.pixels[pos]!=screen.pixels[pos])return 4;
            if(screen.pixels[pos]!=scene.colors[scene.background.pixels[y*scene.background.width+x]])++ink;
        }
        if(ink<50)return 5;
        preview->step();
    }
    preview->open(room);
    if(preview->ticks)return 6;
    using Phase=Preview::Phase;
    auto talk=[&](isla::Point p){
        preview->click(p);
        for(int i=0;i<500&&preview->phase==Phase::Approach;++i)preview->step();
        preview->draw();
        return preview->phase==Phase::Greeting;
    };
    preview->click({160,120});
    preview->finish();
    if(preview->speaker||!preview->hero.path.empty())return 7;
    if(!talk({160,120})||preview->speaker!=&cast[0])return 8;
    preview->click({250,186});
    if(preview->phase!=Phase::Menu)return 9;
    preview->draw();
    preview->choose(2);
    if(preview->phase!=Phase::Menu)return 10;
    for(int i:{1,0}){
        preview->click({10,150+14*i});
        if(preview->phase!=Phase::Question||preview->choice!=i)return 11;
        preview->draw();
        preview->advance();
        if(preview->phase!=Phase::Answer)return 12;
        preview->draw();
        preview->advance();
        if(preview->phase!=Phase::Menu)return 13;
    }
    preview->click({14,190});
    if(preview->speaker||!preview->active())return 14;
    if(!talk({0,0})||preview->speaker!=&cast[1])return 15;
    preview->advance();
    if(preview->speaker)return 16;
    preview->click({160,120});
    preview->open(room);
    if(preview->speaker||preview->phase!=Phase::Idle)return 17;
    // El inspector incluye también las variables de conversaciones en otras
    // salas. Solo las preguntas mencionan la variable pista.
    preview->inspect();
    preview->draw();
    if(!preview->inspecting||!preview->flags.empty()||
       preview->variables!=std::vector<std::string>{"abierta","llave","permiso","pista","sellado"})return 18;
    preview->inspect();
    auto copy=std::find_if(rooms.begin(),rooms.end(),[](auto& r){return r.first.ends_with(U" Copia");});
    if(copy==rooms.end())return 19;
    preview->open(int(copy-rooms.begin()));
    preview->click({290,60});preview->step();
    if(preview->message!=U"Falta un requisito"||!preview->flags.empty())return 20;
    // Las variables adicionales aparecen en el inspector aunque ninguna acción las cambie.
    // Verifica las ocho combinaciones del cofre y las cuatro de la primera pregunta.
    const auto& chest=rules.at({preview->index,496});
    const auto& question=actors.at(preview->index).at(0).dialogue.choices.at(0).rule;
    for(int bits=0;bits<8;++bits){
        preview->flags.clear();
        if(bits&1)preview->flags.insert("llave");
        if(bits&2)preview->flags.insert("pista");
        if(bits&4)preview->flags.insert("sellado");
        if(preview->matches(chest)!=(bits==3))return 59;
    }
    for(int bits=0;bits<4;++bits){
        preview->flags.clear();
        if(bits&1)preview->flags.insert("abierta");
        if(bits&2)preview->flags.insert("permiso");
        if(preview->matches(question)!=(bits!=0))return 60;
    }
    preview->flags.clear();
    auto ask=[&](){
        if(!talk({160,120}))return false;
        preview->advance();
        return preview->phase==Phase::Menu&&preview->visibleChoices()==std::vector<int>{1,2};
    };
    if(!ask())return 21;
    preview->choose(0);
    if(preview->phase!=Phase::Question||preview->choice!=1)return 22;
    preview->finish();
    if(!preview->flags.empty()||preview->speaker||!ask())return 23;
    preview->draw();
    preview->click({10,150});
    preview->draw();
    if(preview->phase!=Phase::Question||preview->choice!=1||!preview->flags.empty())return 24;
    preview->advance();
    if(preview->phase!=Phase::Answer||preview->choice!=1||!preview->flags.contains("llave"))return 25;
    preview->draw();
    preview->advance();
    if(preview->phase!=Phase::Menu||preview->visibleChoices()!=std::vector<int>{2})return 26;
    preview->finish();
    preview->click({290,60});preview->step();
    if(preview->message!=U"Falta un requisito"||preview->flags.contains("abierta"))return 61;
    if(!talk({160,120}))return 62;
    preview->advance();
    preview->choose(1);
    if(preview->phase!=Phase::Menu)return 27;
    preview->choose(0);
    if(preview->choice!=2||preview->flags.contains("pista"))return 28;
    preview->advance();
    if(!preview->flags.contains("pista")||preview->phase!=Phase::Answer)return 29;
    preview->advance();
    if(preview->speaker||preview->phase!=Phase::Idle)return 30;
    // El cofre comprueba la llave del diálogo y habilita la pregunta 0.
    preview->click({290,60});preview->step();
    if(preview->message!=U"Cofre abierto"||!preview->flags.contains("abierta"))return 31;
    if(!talk({160,120}))return 32;
    preview->advance();
    if(preview->visibleChoices()!=std::vector<int>{0})return 33;
    preview->choose(0);
    if(!preview->flags.contains("abierta")||preview->phase!=Phase::Question)return 34;
    preview->advance();
    if(preview->flags.contains("abierta")||preview->phase!=Phase::Answer)return 35;
    preview->advance();
    if(preview->speaker||!talk({160,120}))return 36;
    preview->advance();
    if(preview->phase!=Phase::Idle||preview->speaker)return 37;
    preview->close();
    if(!preview->flags.empty())return 38;
    // turn y choose son las órdenes de flechas y números del visor F7.
    const int stage=int(copy-rooms.begin());
    preview->open(stage);
    preview->click({0,0});
    preview->turn(-1);
    if(preview->index!=stage||preview->phase!=Phase::Approach)return 39;
    for(int i=0;i<500&&preview->phase==Phase::Approach;++i)preview->step();
    preview->turn(1);
    if(preview->index!=stage||preview->phase!=Phase::Greeting)return 40;
    preview->advance();
    if(preview->phase!=Phase::Menu||preview->topic!="inicio"||preview->choicePage||
       preview->visibleChoices()!=std::vector<int>{0,1,2,3,4})return 41;
    preview->draw();
    preview->turn(-1);
    if(preview->choicePage||preview->index!=stage)return 42;
    preview->click({250,190});
    preview->turn(1);
    if(preview->choicePage!=1||preview->index!=stage)return 43;
    preview->draw();
    preview->click({140,190});
    if(preview->choicePage||preview->phase!=Phase::Menu)return 44;
    preview->turn(1);
    preview->choose(2);
    if(preview->choicePage!=1||preview->phase!=Phase::Menu)return 45;
    // Sin destino se conserva la página al desaparecer la quinta opción.
    preview->click({10,164});
    if(preview->choice!=4||preview->phase!=Phase::Question)return 46;
    preview->advance();preview->advance();
    if(preview->phase!=Phase::Menu||preview->choicePage!=1||!preview->flags.contains("pista")||
       preview->visibleChoices()!=std::vector<int>{0,1,2,3})return 47;
    preview->choose(0);
    preview->turn(-1);
    if(preview->choice!=3||preview->phase!=Phase::Question||preview->flags.contains("llave")
       ||preview->index!=stage||preview->choicePage!=1)return 48;
    preview->advance();
    preview->turn(-1);
    if(preview->phase!=Phase::Answer||preview->topic!="inicio"||!preview->flags.contains("llave")
       ||preview->index!=stage||preview->choicePage!=1)return 49;
    preview->draw();
    preview->advance();
    if(preview->topic!="faro"||preview->choicePage||preview->visibleChoices()!=std::vector<int>{5,6})return 50;
    preview->click({10,150});
    if(preview->choice!=5)return 51;
    preview->advance();preview->advance();
    if(preview->topic!="inicio"||preview->choicePage||preview->visibleChoices()!=std::vector<int>{0,1,2})return 52;
    preview->choose(0);preview->advance();preview->advance();
    if(preview->topic!="faro")return 53;
    preview->choose(1);preview->advance();
    if(preview->phase!=Phase::Answer||preview->choice!=6||preview->flags.contains("llave"))return 54;
    preview->advance();
    if(preview->speaker||preview->phase!=Phase::Idle||preview->choicePage||preview->topic!="inicio")return 55;
    if(!talk({0,0}))return 56;
    preview->advance();preview->turn(1);
    if(preview->choicePage!=1)return 57;
    preview->click({40,190});
    if(preview->speaker||preview->choicePage||preview->index!=stage)return 58;
    std::puts("OK F7, capas, animación, variables, inspector, objetos, temas y paginación");
}
