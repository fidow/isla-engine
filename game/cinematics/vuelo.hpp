#pragma once

namespace lookout::departure {
// SC 131. El paso conserva la fracción de píxel al cambiar de escala.
struct MapFlight {
    Point pos;
    int scale;
    static int distance(Point a,Point b){
        return std::max(std::abs(a.x-b.x),std::abs(a.y-b.y));
    }
    static std::vector<MapFlight> route(Point from,Point to){
        std::vector<MapFlight> frames;
        int length=distance(from,to);
        if(length<2){
            for(int i=1;i<=50;++i)frames.push_back({from,5+10*std::min(i,50-i)});
            return frames;
        }
        int travelled=0,scale=5;
        auto move=[&](int delta){
            scale+=delta;
            int size=std::clamp(scale,5,255);
            travelled=std::min(length*255,travelled+8*size);
            auto coord=[&](int p,int q){return p+int(std::round(double(q-p)*travelled/(length*255)));};
            Point pos{coord(from.x,to.x),coord(from.y,to.y)};
            frames.push_back({pos,size});
            return distance(pos,to);
        };
        while(move(10)>=length/2){}
        while(move(-10)>5){}
        while(scale>5)move(-5);
        return frames;
    }
    // SC 144. Al desbordar la escala la imagen conserva el último tamaño.
    static MapFlight debris(int t){
        int steps=t+1,normal=std::min(35,steps),fast=steps-normal;
        auto p=island::approach872;
        return {{p.x+6*normal+10*fast,p.y-3*normal-5*fast},5+7*normal};
    }
    static int debrisSteps(){
        int n=1;
        while(debris(n-1).pos.x<=320)++n;
        return n;
    }
    void draw(Screen& s,const Costume& suit,Direction dir,int pose,int age)const{
        Actor{suit,pos,dir,{},age*5,pose}.render(s,0,scale,false);
    }
};

// SC 130 espera las dos tareas del primer plano antes de iniciar la persecución.
struct IslandChase {
    std::vector<MapFlight> first=MapFlight::route(island::approach872,{179,19});
    std::vector<MapFlight> second=MapFlight::route({179,19},{260,73});
    std::vector<MapFlight> last=MapFlight::route({260,73},island::approach870);
    int debrisEnd=MapFlight::debrisSteps();
    int pursuit=std::max(int(first.size()),debrisEnd)+15;
    int powAt=pursuit+int(first.size())+30;
    int follow=powAt+int(second.size());
    int biffAt=follow+int(second.size())+30;
    int end=biffAt+int(last.size());
    void draw(Screen& s,int t,const std::array<int,3>& poses)const{
        auto show=[&](const auto& arc,int start,const Costume& suit,Direction dir,int pose){
            int age=t-start;
            if(age>=0&&age<int(arc.size()))arc[age].draw(s,suit,dir,pose,age);
        };
        show(first,0,tumbling,Front,poses[0]);
        if(t<debrisEnd)MapFlight::debris(t).draw(s,debrisAir,Front,6,t);
        show(first,pursuit,chasing,Back,6);
        show(second,powAt,tumbling,Front,poses[1]);
        show(second,follow,chasing,Front,6);
        show(last,biffAt,tumbling,Front,poses[2]);
        if(t>=powAt&&t<powAt+15)s.speech(lines.at("yard0072").front(),179,16,10);
        if(t>=biffAt&&t<biffAt+15)s.speech(lines.at("yard00BD").front(),260,70,14);
    }
    static const IslandChase& sequence(){
        static const IslandChase chase;
        return chase;
    }
};
}
