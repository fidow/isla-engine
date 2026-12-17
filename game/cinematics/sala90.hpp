#pragma once
#include "game/cinematics/cartelas.hpp"
#include "engine/core/random.hpp"

namespace lookout::sala90 {
// SC 151, 152 y 155. Esta pantalla independiente no modifica la partida.
struct Page {
    enum class Phase {Off,Intro,Enter,Digits,Done};
    Phase phase=Phase::Off;
    ScriptRandom random;
    int greeting=0,upper=0,lower=0;
    int elapsed=0,remaining=0;
    std::u32string digits,caption;

    bool active()const{return phase!=Phase::Off;}
    bool input()const{return phase==Phase::Digits;}
    bool waiting()const{return phase==Phase::Enter;}
    void start(){
        phase=Phase::Intro;
        greeting=upper=lower=elapsed=0;
        digits.clear();
        // Tres breakHere iniciales de SC 152, con VAR_TIMER_NEXT=6 a 60 Hz.
        remaining=9;
    }
    void stop(){phase=Phase::Off;}
    void enterNotice(){
        phase=Phase::Enter;
        remaining=11; // SC 151, 00C9: delay(21) a 60 Hz.
    }
    void prompt(){
        // SC 151 elige una variante antes de los sorteos de SC 152 y 150.
        random(int(lines.at("variants").size()));
        int timer=elapsed*2;
        if(timer>100)do{timer/=2;}while(timer>=100);
        for(int i=0;i<=timer;++i)random(2);
        upper=985+random(9);
        lower=976+random(9);
        // SC 152, 00AF–00BF. La cadena 40 inserta la 25, copia de una de las siete de lugar.
        const auto& spaces=lines.at("spaces");
        const auto& place=spaces.at(random(int(spaces.size())));
        caption=lines.at("reply").front();
        if(auto pos=caption.find(U"{spaces}");pos!=caption.npos)caption.replace(pos,8,place);
        phase=Phase::Digits;
    }
    void step(){
        if(!active())return;
        // SC 156 mantiene el sorteo de fondo mientras se espera al jugador.
        if(++elapsed%3==0)random(233);
        if(phase==Phase::Done){
            if(!--remaining)stop();
            return;
        }
        if(waiting()){
            if(remaining>0)--remaining;
            return;
        }
        if(phase!=Phase::Intro||--remaining>0)return;
        if(elapsed!=9)++greeting;
        const auto& texts=lines.at("greetings");
        if(greeting==int(texts.size()))enterNotice();
        else remaining=30+2*int(texts[greeting].size());
    }
    void key(int ascii){
        if(phase==Phase::Intro&&ascii==27){
            enterNotice();
        }else if(waiting()&&!remaining&&(ascii==13||ascii==10)){
            prompt();
        }else if(input()){
            // SC 155 devuelve 11 para retroceso. SC 152 vuelve a borrar las cuatro casillas.
            if(ascii==8)digits.clear();
            else if(ascii>='0'&&ascii<='9'){
                digits.push_back(char32_t(ascii));
                if(digits.size()==4){
                    phase=Phase::Done;
                    remaining=15; // delay(30), sin bloquear el acceso al juego.
                }
            }
        }
    }
    static void centeredText(Screen& s,std::u32string_view text,int y,int ink){
        while(!text.empty()){
            auto end=text.size();
            while(end>1&&Screen::textWidth(departure::narrationFont,text.substr(0,end))>314){
                auto space=text.rfind(U' ',end-1);
                end=space==text.npos?end-1:space;
            }
            centeredCaption(s,text.substr(0,end),y,ink);
            y+=departure::narrationHeight;
            text.remove_prefix(end);
            while(!text.empty()&&text.front()==U' ')text.remove_prefix(1);
        }
    }
    void draw(Screen& s)const{
        if(!active())return;
        s.camera=0;
        s.palette=palette;
        s.mask=foreground;
        if(phase==Phase::Intro||waiting()){
            // RoomColor(0,1) sobre el fondo de índice 1 de la sala 90.
            s.pixels.fill(palette[0]);
            const int greetingInk=s.mode4?5:11; // SC 151, Local[1].
            if(waiting())centeredText(s,lines.at("enter").front(),92,greetingInk);
            else if(elapsed>=9)centeredText(s,lines.at("greetings").at(greeting),92,greetingInk);
            return;
        }
        s.background(background,0);
        for(int id:{upper,lower}){
            const auto& face=faces.at(id);
            s.tile(face.image,face.at,0);
        }
        // Sin Pos en 00BF. El centrado desde el origen por defecto (2,5) se recorta en x=0.
        const int ink=s.mode4?5:3;
        drawNarration(s,caption,{0,5},ink);
        // SC 152, 011B y 0194: fondo de la línea de cifras en Local[10].
        std::fill(s.pixels.begin()+140*Screen::width,s.pixels.begin()+161*Screen::width,palette[s.mode4?3:1]);
        const auto& label=lines.at("prompt").front();
        centeredCaption(s,label.substr(0,label.size()-4)+digits,140,ink);
    }
};
}
