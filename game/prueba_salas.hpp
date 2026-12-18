#pragma once
#include "engine/animation/actor.hpp"
#include "recursos.hpp"
#include "game/cinematics/entrega_objeto.hpp"
#include <map>
#include <algorithm>
#include <memory>
#include <set>

namespace lookout::workshop {
// La prueba tiene su propia pantalla y actor. No modifica la partida ni sus guardados.
struct Preview {
    Screen screen{palette,foreground,font};
    Actor hero{guybrush,{0,0},Front};
    int index=-1,ticks=0;
    const Hotspot* target=nullptr;
    bool resolved=false;
    std::set<std::string> flags;
    Handover handover;
    std::map<std::string,const Placement*> owners;
    std::u32string message;
    std::u32string_view sourceName;
    enum class Phase {Idle,Approach,Greeting,Menu,Question,Giving,Answer};
    Phase phase=Phase::Idle;
    const Placement* speaker=nullptr;
    Point meeting{};
    std::string topic="inicio";
    static constexpr int choicesPerPage=3;
    int choice=0,choicePage=0;
    bool matches(const Rule& rule)const{
        if(rule.required.empty())return true;
        const bool first=flags.contains(rule.required)==rule.expected;
        auto met=[&](const Condition& c){return flags.contains(c.required)==c.expected;};
        if(rule.any)return first||std::any_of(rule.extra.begin(),rule.extra.end(),met);
        return first&&std::all_of(rule.extra.begin(),rule.extra.end(),met);
    }
    void applyChange(const Rule& rule){
        if(rule.change.empty())return;
        owners.erase(rule.change);
        if(rule.value)flags.insert(rule.change);
        else flags.erase(rule.change);
    }
    // Las filas se compactan al ocultar preguntas. La respuesta conserva el índice original.
    std::vector<int> visibleChoices()const{
        std::vector<int> visible;
        if(!speaker)return visible;
        const auto& options=speaker->dialogue.choices;
        for(int i=0;i<int(options.size());++i)
            if(options[i].topic==topic&&matches(options[i].rule)
               &&(options[i].give.empty()||flags.contains(options[i].give)))visible.push_back(i);
        return visible;
    }
    static int choicePages(int count){return (count+choicesPerPage-1)/choicesPerPage;}
    void finish(){
        if(phase==Phase::Approach)hero.path.clear();
        if(phase==Phase::Giving&&handover.tick>=Handover::transfer)
            applyChange(speaker->dialogue.choices[choice].rule);
        speaker=nullptr;
        topic="inicio";choice=choicePage=0;
        phase=Phase::Idle;
    }
    void advance(){
        if(phase==Phase::Question){
            const auto& option=speaker->dialogue.choices[choice];
            if(!option.give.empty()){
                handover.start(hero.pos,speaker->pos);
                phase=Phase::Giving;
                return;
            }
            phase=Phase::Answer;
            applyChange(option.rule);
        }else if(phase==Phase::Greeting||phase==Phase::Answer){
            if(phase==Phase::Answer){
                const auto& next=speaker->dialogue.choices[choice].nextTopic;
                if(next=="fin"){finish();return;}
                if(!next.empty()){topic=next;choicePage=0;}
            }
            const int pages=choicePages(int(visibleChoices().size()));
            if(!pages){finish();return;}
            choicePage=std::min(choicePage,pages-1);
            phase=Phase::Menu;
        }
    }
    void choose(int row){
        if(phase!=Phase::Menu||row<0||row>3)return;
        if(row==3){finish();return;}
        const auto visible=visibleChoices();
        const int offset=choicePage*choicesPerPage+row;
        if(offset>=int(visible.size()))return;
        choice=visible[offset];
        phase=Phase::Question;
    }
    const Placement* hit(Point p){
        auto& cast=actors.at(index);
        if(cast.empty())return nullptr;
        std::array<Color,256> solid;
        solid.fill(0xffffffff);
        auto buffer=std::make_unique<Screen>(solid.data(),room().mask,font);
        auto& probe=*buffer;
        probe.camera=screen.camera;
        const bool masked=room().background.rgb&&room().mask.pixels;
        const int pixel=p.y*Screen::width+p.x;
        // En salas con planos, resolver el clic en el orden inverso del dibujo.
        // Un píxel cubierto por el protagonista o por un figurante no da acceso
        // a una conversación detrás de él.
        if(masked){
            drawHero(probe);
            if(probe.pixels[pixel])return nullptr;
        }
        for(auto it=cast.rbegin();it!=cast.rend();++it){
            if(!masked&&it->dialogue.name.empty())continue;
            drawActor(probe,*it);
            if(probe.pixels[pixel])return it->dialogue.name.empty()?nullptr:&*it;
            if(!masked&&std::abs(p.x+screen.camera-it->pos.x)<=6&&std::abs(p.y-it->pos.y)<=5)
                return &*it;
        }
        return nullptr;
    }
    void drawDialogue(){
        const auto& d=speaker->dialogue;
        if(phase==Phase::Giving){
            const auto& item=d.choices[choice].give;
            screen.label(U"Entregar "+std::u32string(item.begin(),item.end()),{5,149},14);
            screen.label(d.name,{5,166},15);
            return;
        }
        if(phase==Phase::Menu){
            const auto visible=visibleChoices();
            const int first=choicePage*choicesPerPage;
            for(int i=0;i<choicesPerPage&&first+i<int(visible.size());++i){
                const auto& question=d.choices[visible[first+i]].question;
                auto text=std::u32string(1,char32_t(U'1'+i))+U". "+question;
                while(screen.textWidth(text)>291)text.pop_back();
                if(text.size()<3+question.size())text+=U"...";
                screen.label(text,{5,146+14*i},15);
            }
            screen.label(U"4. Terminar",{5,188},11);
            const int pages=choicePages(int(visible.size()));
            if(pages>1){
                auto counter=std::to_string(choicePage+1)+"/"+std::to_string(pages);
                screen.label(std::u32string(counter.begin(),counter.end()),{80,188},14);
                screen.label(U"< Anterior",{119,188},choicePage>0?11:7);
                screen.label(U"Siguiente >",{223,188},choicePage+1<pages?11:7);
            }
            return;
        }
        bool asking=phase==Phase::Question;
        auto at=asking?hero.pos:speaker->pos;
        const auto& line=phase==Phase::Greeting?d.greeting:
            (asking?d.choices[choice].question:d.choices[choice].answer);
        screen.speech(line,at.x-screen.camera,at.y-53,asking?15:14);
        screen.label(asking?U"Guybrush":d.name,{5,149},14);
        screen.label(U"Continuar >",{5,181},11);
    }
    bool active()const{return index>=0;}
    const Room& room()const{return *rooms.at(index).second;}
    // El panel se abre sobre la escena en pausa. Solo muestra variables declaradas.
    bool inspecting=false;
    int page=0;
    static constexpr int pageSize=10;
    std::vector<std::string> variables;
    void inspect(){
        inspecting=!inspecting;
        if(!inspecting)return;
        std::set<std::string> names;
        auto collect=[&](const Rule& rule){
            if(!rule.required.empty())names.insert(rule.required);
            for(const auto& condition:rule.extra)names.insert(condition.required);
            if(!rule.change.empty())names.insert(rule.change);
        };
        for(const auto& [key,rule]:rules)collect(rule);
        for(const auto& cast:actors)for(const auto& actor:cast)
            for(const auto& option:actor.dialogue.choices){
                collect(option.rule);
                if(!option.give.empty())names.insert(option.give);
            }
        variables.assign(names.begin(),names.end());
        page=0;
    }
    void turn(int delta){
        if(inspecting)page=std::clamp(page+delta,0,std::max(0,(int(variables.size())-1)/pageSize));
        else if(phase==Phase::Menu){
            const int pages=choicePages(int(visibleChoices().size()));
            choicePage=std::clamp(choicePage+delta,0,std::max(0,pages-1));
        }else if(!speaker)open(index+delta);
    }
    void drawVariables(){
        screen.pixels.fill(0xff091d32);
        screen.label(U"Variables del puzle",{8,6},14);
        if(variables.empty())screen.label(U"Sin variables en estas salas",{8,34},15);
        for(int i=0;i<pageSize;++i){
            int n=page*pageSize+i;
            if(n>=int(variables.size()))break;
            const auto& name=variables[n];
            bool on=flags.contains(name);
            screen.label(std::u32string(name.begin(),name.end()),{8,25+15*i},15);
            if(auto held=owners.find(name);held!=owners.end()){
                std::u32string_view who=held->second->dialogue.name;
                while(!who.empty()&&screen.textWidth(who)>110)who.remove_suffix(1);
                screen.label(who,{196,25+15*i},14);
            }else screen.label(on?U"Sí":U"No",{275,25+15*i},on?11:7);
        }
        if(page)screen.label(U"< Anterior",{5,183},11);
        screen.label(U"Volver",{137,183},14);
        if((page+1)*pageSize<int(variables.size()))screen.label(U"Siguiente >",{228,183},11);
    }
    void clearMessage(){message.clear();sourceName={};}
    void close(){
        finish();index=-1;target=nullptr;hero.path.clear();
        clearMessage();flags.clear();owners.clear();inspecting=false;
    }
    void open(int number=0){
        if(rooms.empty())return;
        index=(number+int(rooms.size()))%int(rooms.size());
        finish();clearMessage();ticks=0;
        const auto& r=room();
        const auto& entry=r.objects.front();
        hero.pos=nearest(r.map,entry.approach).point;
        hero.facing=Direction(entry.facing);
        target=nullptr;hero.path.clear();hero.tick=0;
        screen.camera=std::clamp(hero.pos.x-160,0,std::max(0,r.background.width-320));
    }
    void click(Point p){
        if(p.x<0||p.x>=320||p.y<0||p.y>=200)return;
        if(inspecting){
            if(p.y>=179){
                if(p.x<102)turn(-1);
                else if(p.x>=218)turn(1);
                else inspect();
            }
            return;
        }
        if(!speaker&&p.y>=144&&p.y<179&&p.x>=222){inspect();return;}
        clearMessage();
        if(phase==Phase::Menu){
            if(p.y>=186&&p.x>=110&&int(visibleChoices().size())>choicesPerPage)
                turn(p.x<212?-1:1);
            else if(p.y>=144)choose((p.y-144)/14);
            return;
        }
        if(speaker&&phase!=Phase::Approach){advance();return;}
        if(p.y>=144){
            if(p.y>=179){
                if(p.x<102)open(index-1);
                else if(p.x>=218)open(index+1);
                else close();
            }
            return;
        }
        finish();
        target=nullptr;
        if(auto actor=hit(p)){
            auto at=actor->pos;
            at.x+=hero.pos.x<=at.x?-24:24;
            auto stop=nearest(room().map,at);
            if(stop.area<0)return;
            meeting=stop.point;
            hero.walk(room().map,meeting);
            speaker=actor;
            phase=Phase::Approach;
            return;
        }
        p.x+=screen.camera;
        for(const auto& obj:room().objects){
            if(obj.id!=0&&obj.contains(p)){target=&obj;break;}
        }
        resolved=false;
        if(target&&target->interactAtDistance)hero.path.clear();
        else hero.walk(room().map,target?target->approach:p);
    }
    void interact(){
        // El destino sigue seleccionado para mostrar su nombre, pero el clic se consume una vez.
        resolved=true;
        hero.facing=Direction(target->facing);
        if(!target->interactAtDistance){
            auto arrival=nearest(room().map,target->approach);
            if(arrival.area<0||hero.pos!=arrival.point)return;
        }
        const auto key=std::pair{index,target->id};
        auto rule=rules.find(key);
        if(rule!=rules.end()){
            const auto& r=rule->second;
            if(!matches(r)){
                message=r.blocked.substr(0,72);
                return;
            }
            applyChange(r);
        }
        const auto* source=target;
        if(auto exit=exits.find(key);exit!=exits.end())open(exit->second);
        if(rule!=rules.end()){
            message=rule->second.success.substr(0,72);
            if(!target&&!message.empty())sourceName=source->name;
        }
    }
    void step(){
        if(inspecting)return;
        ++ticks;
        if(phase==Phase::Giving){
            const auto& option=speaker->dialogue.choices[choice];
            if(handover.step()){
                flags.erase(option.give);
                owners[option.give]=speaker;
            }
            if(handover.tick==Handover::end){
                applyChange(option.rule);
                phase=Phase::Answer;
            }
            return;
        }
        hero.step();
        if(phase==Phase::Approach&&hero.path.empty()){
            if(hero.pos!=meeting)finish();
            else {
                hero.facing=hero.pos.x<speaker->pos.x?Right:Left;
                phase=Phase::Greeting;
            }
        }
        if(target&&!resolved&&hero.path.empty())interact();
        int goal=std::clamp(hero.pos.x-160,0,std::max(0,room().background.width-320));
        screen.camera+=std::clamp(goal-screen.camera,-6,6);
    }
    void drawActor(Screen& out,const Placement& actor){
        const auto& suit=*actor.costume;
        int side=actor.action%4,pose=actor.action/4;
        // Las poses 1 a 3 ya seleccionan base, marcha o reposo.
        if(phase==Phase::Giving&&speaker==&actor){
            Actor receiver{suit,actor.pos,handover.receiver,{},handover.receiverAge(),handover.receiverPose()};
            receiver.render(out,0,255,actor.depth,false);
            return;
        }
        Actor sample{suit,actor.pos,Direction(side),{},ticks,pose};
        sample.renderActions(out,0,255,actor.depth,suit,0,nullptr,false,0,0,{},pose>3);
    }
    void drawHero(Screen& out){
        const auto& r=room();
        auto area=nearest(r.map,hero.pos).area;
        if(area>=0){
            const auto& a=r.map.areas.at(area);
            if(phase==Phase::Giving){
                Actor giver{hero.costume,hero.pos,handover.giver,{},handover.giverAge(),handover.giverPose()};
                giver.render(out,0,r.actorScale(a,hero.pos.y),a.depth,false);
            }else hero.render(out,0,r.actorScale(a,hero.pos.y),a.depth,false);
        }
    }
    void draw(){
        const auto& r=room();
        screen.palette=r.colors;screen.mask=r.mask;
        if(inspecting){drawVariables();return;}
        screen.background(r.background,0);
        for(const auto& actor:actors.at(index))drawActor(screen,actor);
        drawHero(screen);
        std::fill(screen.pixels.begin()+320*144,screen.pixels.end(),0xff091d32);
        if(speaker&&phase!=Phase::Approach){drawDialogue();return;}
        if(!message.empty())screen.speech(message,hero.pos.x-screen.camera,hero.pos.y-53,15);
        std::u32string_view title=rooms[index].first;
        while(!title.empty()&&screen.textWidth(title)>211)title.remove_suffix(1);
        screen.label(title,{5,148},14);
        if(!speaker)screen.label(U"Variables",{234,148},11);
        if(speaker)screen.label(speaker->dialogue.name,{5,162},15);
        else if(target)screen.label(target->name,{5,162},15);
        else if(!sourceName.empty())screen.label(sourceName,{5,162},15);
        else screen.label(U"Pulsa para caminar",{5,162},15);
        screen.label(U"< Anterior",{5,183},11);
        screen.label(U"Salir",{142,183},14);
        screen.label(U"Siguiente >",{228,183},11);
    }
};
}
