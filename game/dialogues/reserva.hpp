#pragma once
#include "game/rooms/isla.hpp"
#include "engine/dialogue/dialogue.hpp"

namespace lookout {
// LS 204, calle alta. Sólo los tres indicadores de visita sobreviven al diálogo.
struct Reservation {
    enum Flag { Asked=1, Informed=2, Booked=4 }; // bits 551, 552 y 553
    enum Phase { Idle, Greeting, Raid, AskReservation, Explain, Confirm, Name, Search, Offer, Leaving, Skipped };
    Phase phase=Idle;
    int memory=0,wait=0;
    Dialogue pages;
    bool active()const{return phase!=Idle;}
    // OC 445 sitúa al protagonista en X=413 y EN al encargado en X=395.
    // Con el borde de la cámara en 368 o más, los dos hablan desde X=80.
    void speak(Voice voice,const std::u32string& line){
        pages.sayWrapped(voice,line,prologue::smallFont,Screen::fixedSpeechWidth(80),voice==Voice::Player?0:8);
    }
    void say(const char* key){
        for(const auto& line:alley::lines.at(key))speak(Voice::Other,line);
    }
    void begin(){
        if(active())return;
        if(memory&Booked){say("reserve001E");phase=Leaving;}
        else if(memory&Informed){say("reserve006D");phase=Confirm;}
        else{say("reserve008F");phase=Greeting;}
    }
    void skip(){
        // LS 204 instala un solo salto en 0014. Escape consume el destino
        // incluso si la respuesta elegida ya había llegado a la despedida.
        if(!active()||phase==Skipped)return;
        pages.clear();
        wait=0;
        say("reserve094C");phase=Skipped;
    }
    void offer(){
        say("reserve076E");
        say("reserve07AA");
        say("reserve07E7");
        phase=Offer;
    }
    void step(){
        bool reading=!pages.empty();
        pages.step();
        if(!pages.empty())return;
        if(phase==Leaving||phase==Skipped){
            // 0971 ve el mensaje borrado en el ciclo siguiente.
            if(!reading&&++wait==isla::ScriptClock::cycles(1)){wait=0;phase=Idle;}
        }else if(phase==AskReservation){
            // 045C marca la pregunta cuando se presenta el menú por primera vez.
            memory|=Informed;
            phase=Explain;
        }else if(phase==Search&&!reading&&--wait==0){
            say("reserve0685");
            say("reserve06B1");
            offer();
        }
    }
    std::vector<std::u32string> options()const{
        if(!pages.empty())return {};
        auto label=[](const char* key){return alley::lines.at(key).front();};
        switch(phase){
            case Greeting:return {label(memory&Asked?"reserve00BC":"reserve011E"),label("reserve017A")};
            case Raid:return {label("reserve0217"),label("reserve0289")};
            case Explain:return {label("reserve036B"),label("reserve03BA"),label("reserve0404")};
            case Confirm:return {label("reserve03BA"),label("reserve0404")};
            case Name:return {label("reserve0564"),label("reserve05B6"),label("reserve0620")};
            case Offer:return {label("reserve080F"),label("reserve0854")};
            default:return {};
        }
    }
    void choose(int i){
        auto labels=options();
        if(i<0||i>=int(labels.size()))return;
        speak(Voice::Player,labels[i]);
        switch(phase){
            case Greeting:
                if(i==1){say("reserve094C");phase=Leaving;}
                else if(memory&Asked){say("reserve0337");phase=AskReservation;}
                else{memory|=Asked;say("reserve01E2");phase=Raid;}
                break;
            case Raid:
                if(i==0){say("reserve0337");phase=AskReservation;}
                else{say("reserve02DA");phase=Leaving;}
                break;
            case Explain:
                if(i==0){
                    say("reserve0477");say("reserve04DE");
                    phase=Confirm;
                    break;
                }
                --i;
                [[fallthrough]];
            case Confirm:
                if(i==0){say("reserve052A");phase=Name;}
                else{say("reserve0717");say("reserve0761");offer();}
                break;
            case Name:
                if(i==0){wait=isla::ScriptClock::delay(60);phase=Search;} // LS 204, 0681
                else{say(i==1?"reserve06C8":"reserve06EE");offer();}
                break;
            case Offer:
                if(i==0){memory|=Booked;say("reserve08B2");}
                else say("reserve0919");
                phase=Leaving;
                break;
            default:break;
        }
    }
};
}
