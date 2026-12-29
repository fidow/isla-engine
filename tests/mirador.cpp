#include "game/rooms/mirador.hpp"
#include <iostream>
#include "engine/navigation/crossing.hpp"
#include "engine/dialogue/dialogue.hpp"
#include "engine/graphics/notice.hpp"
#define CHECK(x) if(!(x)){std::cerr<<"Error linea "<<__LINE__<<" "<<#x<<"\n";return 1;}
int main(int argc,char** argv){
    const bool timings=argc==2&&std::string_view(argv[1])=="--tiempos";
    using namespace lookout;
    if(argc==2&&std::string_view(argv[1])=="--destinos"){
        WalkMap map;
        int count,queries;
        while(std::cin>>count>>queries){
            map.areas.resize(count);
            for(auto& area:map.areas){
                std::cin>>area.flags;
                for(auto& p:area.corners)std::cin>>p.x>>p.y;
            }
            Point p;
            for(int i=0;i<queries;++i){
                std::cin>>p.x>>p.y;
                auto hit=isla::walkTarget(map,p);
                std::cout<<hit.area<<' '<<hit.point.x<<' '<<hit.point.y<<'\n';
            }
        }
        return 0;
    }
    if(argc==2&&std::string_view(argv[1])=="--fronteras"){
        Area a{},b{};
        Point p,q;
        int last;
        while(std::cin>>p.x>>p.y>>q.x>>q.y>>last){
            for(auto& pt:a.corners)std::cin>>pt.x>>pt.y;
            for(auto& pt:b.corners)std::cin>>pt.x>>pt.y;
            auto hit=isla::crossing(a,b,p,q,last!=0);
            if(!hit)std::cout<<"-1 0 0\n";
            else std::cout<<hit->direct<<' '<<hit->point.x<<' '<<hit->point.y<<'\n';
        }
        return 0;
    }
    const bool interrupt=argc==2&&std::string_view(argv[1])=="--interrumpir-giro";
    if(interrupt||(argc==2&&std::string_view(argv[1])=="--giro")){
        struct Sample : Mirador {
            using Mirador::walkTo;
            using Mirador::lookoutMoving;
        };
        static Sample sample;
        int x,y,face,tx,ty,arrival;
        while(std::cin>>x>>y>>face>>tx>>ty>>arrival){
            sample.hero.pos={x,y};
            sample.hero.facing=Direction(face);
            sample.exploreLookout();
            sample.walkTo({tx,ty},arrival);
            int offset=0;
            if(interrupt){
                int ticks,u,v,facing;
                CHECK(std::cin>>ticks>>u>>v>>facing)
                for(int n=0;n<ticks;++n)sample.step();
                CHECK(sample.lookoutMoving())
                sample.walkTo({u,v},facing);
                offset=ticks%3;
            }
            int i=0;
            do{
                CHECK(++i<90)
                for(int n=offset;n<3;++n)sample.step();
                offset=0;
                std::cout<<sample.hero.pos.x<<' '<<sample.hero.pos.y<<' '
                         <<int(sample.hero.facing)<<' '<<sample.lookoutMoving()<<' ';
            }while(sample.lookoutMoving());
            std::cout<<'\n';
        }
        return 0;
    }
    if(argc==2&&std::string_view(argv[1])=="--desvio"){
        static Mirador sample;
        int x,y,face,tx,ty,cycles,u,v,offset;
        while(std::cin>>x>>y>>face>>tx>>ty>>cycles>>u>>v>>offset){
            sample.hero.pos={x,y};
            sample.hero.facing=Direction(face);
            sample.exploreLookout();
            sample.click({tx,ty});
            for(int i=0;i<cycles*3+offset;++i)sample.step();
            CHECK(!sample.hero.path.empty())
            sample.click({u,v});
            for(int i=0;!sample.hero.path.empty();++i){
                CHECK(i<90)
                for(int n=offset;n<3;++n)sample.step();
                offset=0;
                std::cout<<sample.hero.pos.x<<' '<<sample.hero.pos.y<<' '<<int(sample.hero.facing)<<' ';
            }
            std::cout<<'\n';
        }
        return 0;
    }
    if(argc==2&&std::string_view(argv[1])=="--paseo"){
        static Mirador sample;
        int x,y;
        while(std::cin>>x>>y){
            if(x<0){
                sample.hero.pos={-x,y};
                sample.exploreLookout();
                continue;
            }
            sample.click({x,y});
            for(int i=0;!sample.hero.path.empty();++i){
                CHECK(i<90)
                for(int n=0;n<3;++n)sample.step();
                std::cout<<sample.hero.pos.x<<' '<<sample.hero.pos.y<<' ';
            }
            std::cout<<'\n';
        }
        return 0;
    }
    const bool positions=argc==2&&std::string_view(argv[1])=="--pasos";
    if(argc==2&&std::string_view(argv[1])=="--escalas"){
        Room sample=lookout::scene;
        Area area{};area.scale=32768;
        int a,y0,b,y1;
        while(std::cin>>a>>y0>>b>>y1){
            sample.scaling={{a,y0,b,y1}};
            for(int y=0;y<200;++y)std::cout<<sample.actorScale(area,y)<<' ';
            std::cout<<'\n';
        }
        return 0;
    }
    using Speed=isla::TextSpeed;
    CHECK(Speed::level()==6)
    Dialogue queued;
    queued.say(Voice::Player,U"1234567");
    queued.say(Voice::Player,U"1234567");
    queued.say(Voice::Other,U"",0,17);
    queued.say(Voice::Player,U"1234567",0,0,0,6);
    for(int i=0;i<10;++i)Speed::change(1);
    CHECK(Speed::level()==9&&queued.current().duration==42)
    queued.advance();
    CHECK(queued.current().duration==30)
    for(int i=0;i<10;++i)Speed::change(-1);
    CHECK(Speed::level()==0&&queued.current().duration==30)
    queued.advance();
    CHECK(queued.current().duration==17)
    queued.advance();
    CHECK(queued.current().duration==66)
    for(int i=0;i<6;++i)Speed::change(1);
    Dialogue saved;
    saved.say(Voice::Other,U"1234567");
    CHECK(!saved.resume(1,64)&&saved.resume(1,63))
    CHECK(saved.current().duration==63)
    Mirador scene;
    {
        const bool dump=argc==2&&std::string_view(argv[1])=="--avisos";
        isla::StatusBand band;
        CHECK(!band.active())
        auto& surface=scene.screen;
        for(int level=0;level<=10;++level){
            if(level==10){
                band.showVersion();
                CHECK(band.version()&&!band.elapsed(90000))
            }else{
                band.speed(level,1100);
                CHECK(!band.version()&&!band.elapsed(2625)&&band.elapsed(2626))
                band.speed(level,2500);
                CHECK(!band.elapsed(2626)&&!band.elapsed(4025)&&band.elapsed(4026))
            }
            surface.pixels.fill(0);
            band.draw(surface);
            int count=0;
            for(int i=0;i<320*200;++i){
                auto p=surface.pixels[i];
                if(i<320*80||i>=320*92){CHECK(!p) continue;}
                bool ink=p==surface.inkColor(9);
                CHECK(ink||p==surface.inkColor(0))
                count+=ink;
                if(dump)std::cout<<(ink?'9':'0');
            }
            CHECK(count==(level==10?1214:988))
            if(dump)std::cout<<'\n';
            band.close();
            CHECK(!band.active())
        }
        surface.pixels.fill(0);
        if(dump)return 0;
    }
    CHECK(walkmap.areas.size()==5)
    CHECK((nearest(walkmap,approach498).point==Point{154,106}))
    CHECK(route(walkmap,{320,72},approach498).size()>=3)
    CHECK(opening.size()==12)
    int pages=0,expected=0;
    for(auto& speech:opening)expected+=int(speech.size());
    std::u32string last;
    CHECK((scene.hero.pos==Point{312,73}&&scene.hero.facing==Front))
    int ticks=0,pose7=0,pose8=0,turn=0,watchTurn=0,heroTurn=0,lastEnd=0;
    constexpr Point downhill[]={{307,74},{302,76},{297,78},{292,79},{287,81},{282,83},
                               {277,85},{272,86},{267,88},{261,90},{257,92}};
    // Las huellas proceden de partida_web_inicio.py. Se usan los seis
    // bits del DAC por canal y la edad local del gesto o de la llama.
    auto sample=[&](int left,int top,int width,int height){
        scene.draw();
        unsigned h=2166136261u;
        for(int y=top;y<top+height;++y)for(int x=left;x<left+width;++x)
            h=(h^(scene.screen.pixels[320*y+x]&0xfcfcfc))*16777619u;
        return h;
    };
    constexpr unsigned flames[]={0x8599651fu,0x802b8d07u,0xace07b27u,0xa2080b83u};
    constexpr unsigned heroMouth[]={0x8c923999u,0xd1e24865u,0xba349bc9u};
    constexpr unsigned guardMouth[]={0xc76e5cbdu,0xc98ea44du,0xc76e5cbdu,0xc98ea44du};
    bool walkingAfterPose=false;
    while(!scene.openingScene.done()&&ticks<5000){
        if(ticks<24)CHECK(sample(122,64,25,33)==flames[(ticks/3)%4])
        if(ticks==87||ticks==105)CHECK(sample(240,41,40,52)==0x902deb7du)
        if(ticks==90)CHECK(sample(240,41,40,52)==0x716a55d1u)
        if(ticks==108)CHECK(sample(240,41,40,52)==0x5e89266du)
        if(ticks==123)CHECK(sample(240,41,40,52)==0x78cb7c95u)
        for(int start:{180,219})if(ticks>=start&&ticks<=start+6&&ticks%3==0)
            CHECK(sample(147,59,26,49)==heroMouth[(ticks-start)/3])
        if(ticks>=333&&ticks<=342&&ticks%3==0)
            CHECK(sample(91,60,30,47)==guardMouth[(ticks-333)/3])
        if(ticks==1455)CHECK(sample(147,59,26,49)==0x8c923999u)
        if(ticks==1812)CHECK(sample(231,59,31,49)==0xbaa0479fu)
        if(positions&&!scene.hero.path.empty()){
            auto p=scene.hero.pos,q=scene.hero.path.front();
            std::cout<<ticks<<' '<<p.x<<' '<<p.y<<' '<<q.x<<' '<<q.y<<'\n';
        }
        scene.step();++ticks;
        CHECK(scene.openingStarted==(ticks>=33))
        if(ticks<33)CHECK(scene.hero.path.empty())
        if(ticks==33)CHECK((scene.hero.path==std::deque<Point>{{257,92}}))
        if(ticks>=36&&ticks<=66&&ticks%3==0)
            CHECK(scene.hero.pos==downhill[(ticks-36)/3]&&scene.hero.facing==Front)
        if(pages==20&&scene.guard.facing==Front)++watchTurn;
        if(!scene.line.empty()&&scene.hero.pos.x==244&&scene.hero.facing==Front)++heroTurn;
        if(scene.hero.pose==7)++pose7;
        if(scene.hero.pose==8)++pose8;
        if(pose8&&!walkingAfterPose&&scene.hero.pose!=8){
            CHECK((scene.hero.pos==Point{256,92}&&scene.hero.walkFrame==0&&scene.hero.facing==Front))
            CHECK((!scene.hero.path.empty()&&scene.hero.path.back()==Point{154,106}))
            walkingAfterPose=true;
        }
        if(pages==6&&scene.line.empty()&&scene.guard.facing==Right)++turn;
        if(scene.line!=last&&!scene.line.empty()){
            scene.draw();
            if(pages){
                int silence=0;
                switch(pages){
                case 2:case 4:case 8:case 10:case 13:case 15:case 19:case 22:case 23:silence=3;break;
                case 6:silence=9;break;
                case 20:silence=69;break;
                }
                CHECK(ticks-lastEnd==silence)
            }
            lastEnd=ticks+scene.remaining;
            ++pages;
            const auto rows=scene.openingLines();
            if(timings){
                std::cout<<pages<<" "<<scene.remaining;
                for(const auto& row:rows)std::cout<<" "<<row.size();
                std::cout<<"\n";
            }
            if(pages==2)CHECK(rows.size()==2&&rows.back()==U"pirata!")
            if(pages==13)CHECK(rows.size()==2&&rows.back()==U"hacienda.")
            if(pages==14)CHECK(rows.size()==3&&rows.back()==U"jefe.")
            if(pages==22)CHECK(rows.size()==3&&rows.back()==U"piratas jefe?"&&scene.remaining==111)
            if(pages==1)CHECK(scene.remaining==39)
            if(pages==3)CHECK(scene.remaining==42)
            if(pages==1){
                CHECK(scene.line==U"¡Hola!")
                CHECK(scene.speaker==&scene.hero)
                CHECK((scene.hero.pos==Point{154,106}))
            }
        }
        last=scene.line;
    }
    if(positions)std::cout<<ticks<<' '<<scene.hero.pos.x<<' '<<scene.hero.pos.y<<" 0 0\n";
    CHECK(pages==expected)
    CHECK(pose7==18&&pose8==18&&walkingAfterPose&&turn==6)
    CHECK(watchTurn==3&&heroTurn==3)
    CHECK(scene.stairsReached)
    CHECK(scene.hero.pos==nearest(walkmap,approach494).point)
    Mirador automatic;
    for(const auto& speech:opening)for(const auto& page:speech){
        for(int i=0;i<200&&!automatic.speaker;++i)automatic.step();
        CHECK(automatic.speaker&&automatic.line==page)
        const int wait=automatic.remaining;
        automatic.click({150,90});
        CHECK(automatic.remaining==wait)
        for(int n=0;n<wait;++n)automatic.step();
    }
    CHECK(!automatic.speaker&&automatic.line.empty())
    Mirador walk;
    walk.exploreLookout();
    walk.click({154,106});
    for(int i=0;i<150;++i)walk.step();
    CHECK((walk.hero.pos==Point{154,106}))
    walk.click({271,81});
    for(int i=0;i<150;++i)walk.step();
    CHECK((walk.hero.pos==Point{272,87}))
    CHECK((isla::walkTarget(walkmap,{239,134}).point==Point{241,132}))
    CHECK(isla::walkTarget(walkmap,{258,91}).area==4)
    CHECK(isla::walkTarget(walkmap,{258,91},1).area==1)
    walk.hero.pos={160,106};
    walk.exploreLookout();
    walk.click({198,106});
    for(int i=0;i<3;++i)walk.step();
    CHECK((walk.hero.pos==Point{167,106}))
    walk.click({167,106});
    for(int i=0;i<3;++i)walk.step();
    CHECK((walk.hero.pos==Point{175,106}))
    for(int i=0;i<9;++i){
        walk.click({198,106});
        walk.step();
    }
    CHECK((walk.hero.pos==Point{197,106}))
    walk.hero.pos={160,106};
    walk.exploreLookout();
    walk.click({309,74});
    for(int i=0;i<3;++i)walk.step();
    walk.click({199,106});
    for(int i=0;i<15;++i)walk.step();
    CHECK((walk.hero.pos==Point{199,106}&&!walk.hero.path.empty()))
    for(int i=0;i<3;++i)walk.step();
    CHECK(walk.hero.path.empty()&&walk.hero.facing==Right)
    if(!positions)std::cout<<pages<<" pages, "<<ticks<<" ticks\n";
}
