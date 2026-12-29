#pragma once
#include "engine/core/random.hpp"
#include "game/cinematics/aldea.hpp"

namespace lookout::departure {
// SC 137. El permiso (clase 6 de 312) se obtiene al agotar una serie.
struct NavigatorTalk : NavigatorEyes {
    enum Memory { Met=1, Greeted=2, Thanked=4, Goodbye=8, Asked=16, Explained=32 };
    int memory=0,pleas=0,threats=0;
    bool active=false,worn=false,portrait=false,examining=false;
    bool collarExplained=false; // SC 107, bit 555.
    void examine(){
        examining=portrait=true;
        watch(-1);handover=-1;
    }
    void closeView(){examining=portrait=false;}
    int gazeAge=0,handover=-1;
    // SC 137, 0BE1–0C00. LS 201 va de 4 a 2. La capa 883 aparece
    // cuando el padre vuelve a ejecutarse tras terminar el hijo.
    static constexpr int bareAt=Clock::cycles(5);
    static constexpr int classAt=bareAt+Clock::delay(120);
    int visibleGaze()const{
        return handover<Clock::cycles(1)?gaze:std::max(2,5-handover/Clock::cycles(1));
    }
    // SC 137 coloca los verbos 120–123 a partir de y=161. LS 204 usa toda la fila.
    static constexpr int firstRow=161,rowHeight=10;
    static int optionAt(int y){
        return y<firstRow||y>=Screen::height?-1:(y-firstRow)/rowHeight;
    }
    int pendingReply=-1;
    void step(Dialogue& d){
        if(!portrait)return;
        if(d.empty())respond(d);
        if(!examining&&!active&&d.empty()){
            if(!agreed()||++handover>=classAt)portrait=false;
            return;
        }
        eyes(!examining&&++gazeAge>=Clock::delay(30));
    }
    void draw(Screen& s,const Actions& actions,const Dialogue& d)const{
        drawNavigatorPortrait(s,visibleGaze(),handover>=bareAt);
        if(!d.empty())s.fixedSpeech(d.current().text,160,8,d.current().voice==Voice::Player?15:6);
        else if(active){
            auto choices=options();
            for(int i=0;i<int(choices.size());++i)
                s.label(choices[i],{0,firstRow+i*rowHeight},optionAt(actions.cursor.y)==i?14:2);
        }
    }
    bool agreed()const{return pleas==4||threats==4;}
    bool allowed()const{return agreed()&&(!portrait||examining);}
    bool valid(bool guide)const{
        if(memory<0||memory>63||pleas<0||pleas>4||threats<0||threats>4||(pleas==4&&threats==4))return false;
        if(memory&&(!guide||!(memory&Met)))return false;
        if((pleas||threats||(memory&Explained))&&!(memory&Asked))return false;
        return !worn||allowed();
    }
    void say(Dialogue& d,const char* key,Voice who=Voice::Other)const{
        for(auto& line:lines.at(key)){
            if(portrait)d.sayWrapped(who,line,prologue::smallFont,Screen::fixedSpeechWidth(160));
            else d.say(who,line);
        }
    }
    void begin(Dialogue& d,Location room){
        if(room!=Location::Cliff||allowed()){
            say(d,"nav0048",Voice::Player);say(d,"nav0085");return;
        }
        active=portrait=true;watch(4);gazeAge=0;handover=-1;
        say(d,memory&Asked?"nav0162":memory&Met?"nav01F0":"nav01B7");
        memory|=Met;
    }
    std::vector<std::u32string> options()const{
        if(!active)return {};
        static constexpr const char* please[]={"nav0615","nav066B","nav06BA","nav070F"};
        static constexpr const char* force[]={"nav0771","nav07D9","nav083D","nav089B"};
        auto first=[](const char* key){return lines.at(key).front();};
        if(memory&Asked)return {first("nav05B4"),first(please[pleas]),first(force[threats]),first("nav08FE")};
        return {first("nav0217"),first("nav025B"),first(memory&Thanked?"nav031C":"nav02B4"),first("nav0382")};
    }
    void choose(int i,Dialogue& d){
        if(!active||pendingReply>=0||!d.empty()||i<0||i>3)return;
        d.sayWrapped(Voice::Player,options()[i],prologue::smallFont,Screen::fixedSpeechWidth(160));
        pendingReply=i;
    }
    void advance(Dialogue& d){
        d.advance();
        if(d.empty())respond(d);
    }
    void respond(Dialogue& d){
        // LS 204 entrega la elección a SC 137 cuando termina la frase de Guybrush.
        if(pendingReply<0)return;
        int i=pendingReply;
        pendingReply=-1;
        if(!(memory&Asked)){
            switch(i){
            case 0:say(d,memory&Greeted?"nav040F":"nav0401");memory|=Greeted;break;
            case 1:say(d,"nav0562");memory|=Asked;break;
            case 2:say(d,memory&Thanked?"nav04BA":"nav045F");memory|=Thanked;break;
            case 3:
                if(!(memory&Goodbye)){say(d,"nav051E");say(d,"nav052E",Voice::Player);}
                memory|=Goodbye;active=false;break;
            }
            return;
        }
        switch(i){
        case 0:say(d,memory&Explained?"nav0A19":"nav09C5");memory|=Explained;break;
        case 1:say(d,++pleas==4?"nav0A86":"nav0A44");break;
        case 2:{
            static constexpr const char* answers[]={"nav0AB0","nav0ADF","nav0B12","nav0B80"};
            if(threats==3)d.say(Voice::Other,U"",0,Clock::delay(120));
            say(d,answers[threats++]);break;
        }
        case 3:say(d,"nav0987");active=false;break;
        }
        if(agreed()){say(d,"nav0BA4");active=false;}
    }
    // OC 312, 025A. La orden aceptada lanza SC 138. El bit 357 se
    // activa al terminar el efecto del actor 12, incluso al usar tinta.
    bool interact(Dialogue& d,Location room,Verb verb,bool holding){
        if(verb==Verb::Look)say(d,worn?"neck00A5":"neck00E3",Voice::Player);
        else if(verb==Verb::Give)say(d,"neck017A",Voice::Player);
        else if(worn)worn=false;
        else if(holding)say(d,"neck028E",Voice::Player);
        else if(room!=Location::Cliff)say(d,"neck0260",Voice::Player);
        else if(!allowed())say(d,"neck022E");
        else return true;
        return false;
    }
};
}
