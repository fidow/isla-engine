#pragma once
#include <tuple>

// Salida de --voces para research/voces_taberna.py. Guardar una vez cada
// página distinta con su hablante, colocación, plazo e índices de color.
struct TavernVoices {
    std::set<std::tuple<int,bool,int,std::u32string>> seen;
    isla::Color colors[256];
    isla::Screen surface{colors,pub::vendor::scene.mask,font,prologue::smallFont,9};
    TavernVoices(){
        for(int i=0;i<256;++i)colors[i]=i;
    }
    void capture(const pub::Session& state,Point hero={},int camera=0,int source=0){
        if(state.pages.empty()||state.holding())return;
        const auto& page=state.pages.current();
        if(page.duration!=page.initial)return;
        if(!source){
            switch(state.guest){
                case Guest::Leaders:
                    if(page.pose!=9)return;
                    source=220;camera=320;break;
                case Guest::Dog:source=222;camera=state.dogPan?80:0;break;
                case Guest::Mancomb:source=88;break;
                case Guest::Estevan:source=89;break;
                case Guest::Vendor:source=90;break;
                default:return;
            }
        }
        bool player=page.voice==Voice::Player;
        if(!seen.emplace(source,player,camera,page.text).second)return;
        auto draw=[&](const pub::Session& s){
            surface.camera=camera;
            surface.pixels.fill(254);
            s.drawSpeech(surface,hero);
        };
        draw(state);
        CHECK(std::any_of(surface.pixels.begin(),surface.pixels.begin()+320*144,[](auto x){return x!=254;}));
        int visible=page.initial;
        if(source==220){
            // Cada vuelta incluye la pausa que sigue al borrado del texto.
            auto test=state;
            auto frame=surface.pixels;
            int repeats=page.text==pub::script.at(Line::three).front()?1:3;
            for(int n=0;n<repeats;++n){
                CHECK(!test.pages.empty()&&test.pages.current().text==page.text);
                int clear=page.initial;
                for(int t=0;t<page.initial;++t){
                    draw(test);
                    if(surface.pixels==frame)CHECK(clear==page.initial);
                    else{
                        CHECK(std::all_of(surface.pixels.begin(),surface.pixels.end(),[](auto p){return p==254;}));
                        clear=std::min(clear,t);
                    }
                    test.step();
                }
                if(n==0)visible=clear;
                CHECK(clear==visible);
            }
            CHECK(test.pages.empty()||test.pages.current().text!=page.text);
            surface.pixels=frame;
        }
        std::cout<<source<<' '<<player<<' '<<hero.x<<' '<<hero.y<<' '<<camera<<' '
                 <<page.initial<<' '<<visible<<' '<<page.text.size();
        for(char32_t c:page.text)std::cout<<' '<<int(c);
        for(int i=0;i<320*144;++i)if(auto p=surface.pixels[i];p!=254)std::cout<<' '<<i<<' '<<p;
        std::cout<<'\n';
    }
    void drain(pub::Session& s){
        for(int t=0;!s.pages.empty();++t){
            CHECK(t<18000);
            capture(s);
            s.step();
        }
    }
    void extras(){
        // El segundo saludo, la publicidad adicional al interrumpir la
        // oferta y las visitas al perro después de oír su historia.
        Town town;
        for(auto who:{Guest::Mancomb,Guest::Estevan}){
            pub::Session s;
            s.memory.metEstevan=s.memory.metMancomb=true;
            s.memory.offended=true;
            s.begin(who,town);
            drain(s);
            if(who==Guest::Mancomb){
                CHECK(s.options().front()==Line::yourName);
                s.select(0);
                drain(s);
            }
        }
        pub::Session sailor;
        sailor.memory.knowsGovernor=sailor.memory.knowsRejection=true;
        sailor.begin(Guest::Estevan,town);
        drain(sailor);
        CHECK(sailor.options().at(1)==Line::whoPirate);
        sailor.select(1);
        drain(sailor);
        pub::Session vendor;
        vendor.begin(Guest::Vendor,town);
        drain(vendor);
        vendor.select(2);
        vendor.advance();
        vendor.skip();
        drain(vendor);
        for(int i=0;i<128;++i){
            pub::Session dog;
            dog.memory.dogStory=true;
            dog.begin(Guest::Dog,town);
            drain(dog);
        }
        // El comentario de Guybrush en OC 350 y el rechazo de OC 332
        // suceden sin ejecutar las órdenes de posición de LS 222 y 220.
        auto world=std::make_unique<Coast>();
        auto& g=*world;
        g.key('v');g.location=Location::Bar;
        g.food.place[Kitchen::Fish]=Kitchen::Bag;
        for(bool dog:{true,false}){
            g.screen.camera=dog?0:320;
            g.hero.pos=dog?Point{290,137}:Point{455,136};
            g.hero.path.clear();
            g.key('g');g.click({160,156+9*(1+Kitchen::Fish)});
            g.click(dog?Point{295,116}:Point{120,100});
            for(int i=0;i<220&&!g.barTalk.active();++i)g.step();
            CHECK(g.barTalk.guest==(dog?Guest::Dog:Guest::Leaders));
            for(int t=0;t<500&&!g.barTalk.pages.empty();++t){
                capture(g.barTalk,g.hero.pos,g.screen.camera,dog?350:332);
                g.step();
            }
            CHECK(!g.barTalk.active());
        }
    }
};
