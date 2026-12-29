// Sonda clásica de LS 204, LS 205 y OC 267. Usar con auditoria_mar.py.
#include "game/debug.hpp"
#include <iostream>
#include <stdexcept>
using namespace lookout;
using namespace lookout::departure;

static void check(bool valid,int line){
    if(!valid)throw std::runtime_error(std::to_string(line));
}
#define VERIFY(test) check(bool(test),__LINE__)

static auto sessionOnDeck(int paper=1,unsigned flags=0){
    auto session=debug::create(debug::destinations[debug::Recipe]);
    VERIFY(session);
    auto& game=*session;
    game.location=Location::Deck;
    game.hero.pos=Mutiny::feet(1);
    game.hero.facing=isla::Right;
    game.screen.camera=0;
    game.supplies.paper=paper!=0;
    if(paper==2){
        game.supplies.flame=true;
        game.supplies.burnt=Supplies::burnBit(91);
    }
    game.mutiny.flags=flags;
    game.training.record.scriptRandom={};
    game.draw();
    return session;
}

static void menu(Coast& game){
    game.draw();
    VERIFY(game.mutiny.choosing&&game.talk.pages.empty());
    VERIFY(saveGame(game).empty());
    std::cout<<"M "<<game.mutiny.flags<<" "<<game.mutiny.followup;
    for(int j=144*320;j<200*320;++j)
        if(game.screen.pixels[j]==game.screen.palette[2])std::cout<<" "<<j;
    std::cout<<"\n";
}

static void layers(const Mutiny& crew){
    auto print=[&](int actor,const isla::Costume& clothes){
        auto cells=isla::Actor{clothes,{},isla::Front}.sampleLayers(
            clothes,0,false,crew.pose(actor),0,{},true,
            isla::Actor::OverlayTime::script(crew.poseTime()));
        for(int i=3;i<6;++i)std::cout<<" "<<cells[i];
    };
    print(8,hammock);print(4,resting);print(5,sun);
}

static void voice(Coast& game,int tick){
    const auto& page=game.talk.pages.current();
    int actor=page.pose?page.pose:1;
    isla::Color ink[256];
    for(int i=0;i<256;++i)ink[i]=i;
    isla::Screen words{ink,departure::deck::scene.mask,font,prologue::smallFont,9};
    words.pixels.fill(254);
    words.actorSpeech(page.text,Mutiny::feet(actor),actor==8?12:actor==4?14:15);
    game.draw();
    std::cout<<"V "<<tick<<" "<<actor<<" "<<page.duration<<" "<<page.interruptible;
    for(int j=0;j<320*144;++j)if(auto p=words.pixels[j];p!=254){
        VERIFY(p<256&&game.screen.pixels[j]==game.screen.palette[p]);
        std::cout<<" "<<(256*j+p);
    }
    std::cout<<"\n";
}

static void route(int paper,unsigned flags,int choice,int submenu,char verb='t'){
    auto session=sessionOnDeck(paper,flags);
    auto& game=*session;
    auto& crew=game.mutiny;
    auto& pages=game.talk.pages;
    auto& rng=game.training.record.scriptRandom;
    std::cout<<"R "<<paper<<" "<<flags<<" "<<choice<<" "<<submenu<<" "<<int(verb)<<"\n";
    if(verb=='u'&&choice){
        game.supplies.holdRope=true;
        game.cabin.page=choice==88?1:4;
        game.key('u');
        game.click({170,157+9*(choice==88?1:choice==95?4:2)});
        VERIFY(game.food.selected==choice);
    }else if(verb!='t')game.key(verb);
    game.click({218,118},verb=='t');
    for(int i=0;i<200&&!crew.staging()&&!crew.choosing&&pages.empty();++i)game.step();
    VERIFY(crew.staging()||crew.choosing||(verb=='u'&&!pages.empty()));
    // Mismo origen del generador en ambos lados después del primer sondeo de LS 204.
    rng={};
    for(int t=0;t<1500;t++){
        if(crew.choosing){
            menu(game);
            int i=crew.followup?submenu:choice;
            if(i<0){std::cout<<"E\n";return;}
            if(i==0)game.click({25,136});
            else if(i>=10)game.click({2,i});
            else game.key(char('0'+i));
            VERIFY(crew.staging()&&!crew.choosing);
        }
        if(!pages.empty()&&pages.current().duration==pages.current().initial)voice(game,t);
        if(t%3==0){
            std::cout<<"T "<<t<<" "<<crew.flags<<" "<<crew.hidesPanel()
                     <<" "<<rng.first<<" "<<rng.second;
            layers(crew);
            std::cout<<"\n";
        }
        if(!crew.staging()){
            VERIFY(!pages.blocksInput());
            game.key('l');
            VERIFY(game.actions.selected==isla::Verb::Look);
            std::cout<<"F "<<t<<" "<<crew.flags<<"\n";
            return;
        }
        VERIFY(saveGame(game).empty());
        game.step();
    }
    VERIFY(false);
}

static void idle(){
    auto session=sessionOnDeck();
    auto& game=*session;
    auto& crew=game.mutiny;
    auto& rng=game.training.record.scriptRandom;
    const auto original=saveGame(game);
    VERIFY(!original.empty()&&original.find('~')==original.npos);
    auto previous=loadGame(original);
    VERIFY(previous&&previous->mutiny.restState()==0);
    for(int t=0;t<=12*Mutiny::restPeriod;t++){
        if(t%3==0){
            std::cout<<"I "<<t<<" "<<rng.first<<" "<<rng.second;
            layers(crew);
            std::cout<<"\n";
        }
        if(t%Mutiny::restPeriod==12||t%Mutiny::restPeriod==90){
            auto record=saveGame(game);
            VERIFY(!record.empty());
            auto copy=loadGame(record);
            VERIFY(copy&&copy->mutiny.restState()==crew.restState());
            VERIFY(copy->training.record.scriptRandom==rng);
            for(int j=0;j<3;j++)copy->mutiny.rest(copy->training.record.scriptRandom);
            auto expected=crew;
            auto next=rng;
            for(int j=0;j<3;j++)expected.rest(next);
            VERIFY(copy->mutiny.restState()==expected.restState());
            VERIFY(copy->training.record.scriptRandom==next);
            auto at=record.find('~');
            VERIFY(at!=record.npos);
            for(const auto* bad:{"1","0000000000","0001111111","0011111111","1100000000","010000000x"}){
                auto broken=record;
                broken.replace(at+1,10,bad);
                VERIFY(!loadGame(broken));
            }
        }
        // Aislar el reloj local de LS 205 del sorteo global de SC 156.
        crew.rest(rng);
    }
}

static void pot(int id,unsigned before,bool reversed=false,bool known=true){
    auto session=debug::create(debug::destinations[debug::Recipe]);
    VERIFY(session);
    auto& game=*session;
    game.stew.added=before;
    game.stew.stirred=before!=0;
    game.stew.portion=!game.stew.added[Stew::Barrel];
    game.supplies.paper=known;
    game.draw();game.key('q');
    isla::Point slot{-1,-1};
    for(int i=0;i<42&&slot.x<0;++i){
        for(const auto& item:game.inventorySlots())if(item.id==id)slot=item.origin;
        if(slot.x<0)game.key('a');
    }
    VERIFY(slot.x>=0);
    auto source=isla::Point{196-game.screen.camera,94};
    game.key('u');
    game.click(reversed?slot:source);
    VERIFY(game.food.selected==(reversed?id:176));
    game.click(reversed?source:slot);
    VERIFY(game.pending&&game.pending->id==176&&game.food.usingItem==id);
    for(int i=0;i<180&&!game.stew.reach;++i)game.step();
    VERIFY(game.stew.reach>0);
    int wait=0,pose=game.hero.pose,direction=game.hero.facing;
    int cell=game.hero.sampleLayers(game.hero.costume)[0];
    auto point=game.hero.pos;
    while(game.stew.reach&&wait<50){
        VERIFY(saveGame(game).empty()&&game.hero.pose==pose&&game.stew.added.to_ulong()==before);
        VERIFY(game.hero.sampleLayers(game.hero.costume)[0]==cell);
        game.click({100,92});game.key('l');game.skip();
        game.step();++wait;
    }
    VERIFY(!game.pending&&(game.hero.path.empty()||game.crossing.stage==PassageScene::Vapour));
    const auto& stew=game.stew;
    bool discarded=stew.discarded(id);
    int owner=discarded?0:id==105&&!stew.portion?15:
        ((id==251&&stew.added[Stew::Flag])||(id==391&&stew.added[Stew::Chicken]))?14:1;
    auto& seq=game.crossing;
    bool started=seq.stage==PassageScene::Vapour;
    int effect=game.effects.playing(sounds::effect0028)?28:game.effects.playing(sounds::effect0031)?31:0;
    auto& speech=started?seq.text:game.talk.pages;
    std::cout<<"P "<<id<<" "<<before<<" "<<reversed<<" "<<known<<" "<<wait<<" "<<pose
             <<" "<<direction<<" "<<cell<<" "<<point.x<<" "<<point.y<<" "<<stew.added.to_ulong()
             <<" "<<owner<<" "<<stew.stirred<<" "<<started<<" "<<effect;
    if(!speech.empty())for(auto c:speech.current().text)std::cout<<" "<<unsigned(c);
    std::cout<<"\n";
    if(started){
        VERIFY(saveGame(game).empty());
        game.step();
        VERIFY(seq.stage==PassageScene::Vapour&&seq.tick==1);
    }else{
        game.key('l');
        VERIFY(game.actions.selected==isla::Verb::Look);
        VERIFY(speech.empty()||speech.current().interruptible);
        speech.clear();
        auto loaded=loadGame(saveGame(game));
        VERIFY(loaded&&loaded->stew.encode()==stew.encode());
    }
}

static void recipes(){
    for(int id:{80,81,91,92,175,940})pot(id,0);
    for(int id:{80,81,175})pot(id,0,true);
    for(int i=0;i<8;i++){
        int id=Stew::objects[i];
        for(bool reverse:{false,true}){
            pot(id,0,reverse);
            pot(id,255^(1u<<i),reverse);
        }
    }
    pot(88,1);pot(88,255);pot(88,0,false,false);
}

static void vapour(){
    auto session=debug::create(debug::destinations[debug::Recipe]);
    VERIFY(session);
    auto& game=*session;
    game.stew.added.set();game.stew.stirred=true;game.stew.portion=false;
    game.hero.pos={197,126};
    auto& seq=game.crossing;
    seq.start(game.hero);
    int music=-1,dizzy=-1;
    for(int t=0;t<270;++t){
        if(music<0&&game.music()==&mysteryMusic)music=t;
        if(dizzy<0&&seq.stage==PassageScene::Dizzy)dizzy=t;
        if(seq.stage==PassageScene::Sea){
            std::cout<<music<<" "<<dizzy<<" "<<t-isla::RoomIris::ticks<<"\n";
            return;
        }
        game.step();
    }
    VERIFY(false);
}

int main(int argc,char** argv){
    try{
        if(argc==2&&std::string_view(argv[1])=="--vapor"){vapour();return 0;}
        if(argc==2&&std::string_view(argv[1])=="--olla"){recipes();return 0;}
        idle();
        for(int paper:{0,1,2})for(unsigned f=0;f<=31;++f)
            if(!f||(f&Mutiny::Visited))route(paper,f,-1,0);
        for(int i:{0,1,2,3,4,5})route(1,0,i,1);
        route(1,1,1,1);
        route(1,1,3,1);
        route(1,1,4,2);
        route(1,1,4,0);
        route(1,1,177,170);
        route(1,1,185,0);
        route(2,1,3,1);
        route(1,63,-1,0);
        for(char key:{'l','s','y'})route(1,0,-1,0,key);
        for(int item:{0,88,95,108})route(1,0,item,0,'u');
    }catch(const std::exception& e){std::cerr<<"auditoria_mar.cpp "<<e.what()<<"\n";return 1;}
}
