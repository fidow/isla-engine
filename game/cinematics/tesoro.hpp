#pragma once
#include "game/cinematics/cartelas.hpp"
#include "engine/graphics/camera.hpp"
#include "engine/animation/costume_sound.hpp"
#include "game/rooms/isla.hpp"
#include "engine/dialogue/dialogue.hpp"

namespace lookout::dig {
// Sala 64, secuencia 200. Las pausas se expresan a 30 pasos por segundo.
struct Excavation {
    enum class Phase {Idle,Intro,Start,Dig,PanLeft,Wait,Later,ResumeDig,PanRight,Deep,Bottom,Found,Search,Wow,Inspect,Shirt,Size,
                      Pause,Raise,Lower,Explain,Fill,Refill,PanAway,BeforeCaption,MuchLater,BeforeReturn,Return,BeforeFinish,Finish,PutAway};
    Phase phase=Phase::Idle;
    bool complete=false;
    int elapsed=0;
    Dialogue pages;
    static const isla::SoundCostume& shovel(){
        static const isla::SoundCostume animation(digger);
        return animation;
    }
    Actor actor{shovel().suit,{392,108},Front,{}};
    bool active()const{return phase!=Phase::Idle;}
    using Clock=isla::ScriptClock;
    bool usingShovel()const{
        return active()&&phase!=Phase::Intro&&(phase<Phase::Bottom||phase>=Phase::Fill);
    }
    Actor currentPose()const{
        auto pose=actor;
        pose.tick=pose.tick/Clock::cycles(1)*5;
        return pose;
    }
    int soundRequest()const{
        if(!usingShovel()||actor.tick%Clock::cycles(1))return 0;
        if(!shovel().soundAfter(4*actor.pose+int(actor.facing),actor.tick/Clock::cycles(1)))return 0;
        return phase>=Phase::Return?60:59;
    }
    void say(const Screen& screen,Cue cue){
        const bool caption=cue==Cue::later||cue==Cue::muchLater;
        if(!caption)actor.tick=0;
        for(const auto& page:lines.at(cue)){
            int count=0;
            if(caption)count=int(page.size());
            else{
                for(const auto& row:screen.speechLines(page,screen.actorSpeechWidth(actor.pos)))
                    count+=int(row.size());
            }
            // El guion consulta VAR_HAVE_MSG antes del borrado del mensaje.
            pages.say(Voice::Player,page,0,isla::TextSpeed::ticks(count)+Clock::cycles(1));
        }
    }
    void change(Phase next,int pose=0){
        phase=next;elapsed=actor.tick=0;actor.pose=pose;
    }
    void begin(const Screen& screen){
        if(complete||active())return;
        actor.pos={392,108};
        change(Phase::Intro);say(screen,Cue::quick);
    }
    bool pan(Screen& screen,Phase next,int target){
        phase=next;elapsed=0;
        return isla::FollowCamera::pan(screen.camera,target,0);
    }
    // El salto de LS 200 converge en 01BE con el cierre normal de la escena.
    void skip(Screen& screen,audio::Effects& effects){
        if(!active()||phase>=Phase::Return)return;
        pages.clear();
        effects.stop(sounds::effect0059);
        actor.pos={392,108};
        change(Phase::Return,9);
        // 01F1 no cede si la cámara ya está en la franja de destino.
        if(pan(screen,Phase::Return,176))phase=Phase::BeforeFinish;
    }
    void step(Screen& screen,audio::Effects& effects){
        using enum Phase;
        switch(soundRequest()){
            case 59:effects.play(sounds::effect0059);break;
            case 60:effects.play(sounds::effect0060);break;
        }
        ++elapsed;actor.step();pages.step();
        if(!pages.empty())return;
        auto after=[&](int cycles){return elapsed>=Clock::cycles(cycles);};
        auto arrived=[&](int target){return isla::FollowCamera::pan(screen.camera,target,elapsed);};
        // La cámara y los rótulos no reinician el ciclo de la pala.
        auto resume=[&](Phase next){phase=next;elapsed=0;};
        switch(phase){
            case Intro:change(Start,6);break;
            case Start:if(after(7))change(Dig,2);break;
            case Dig:if(elapsed>=Clock::delay(180))pan(screen,PanLeft,0);break;
            case PanLeft:if(arrived(0))resume(Wait);break;
            case Wait:if(elapsed>=Clock::delay(120)){
                actor.pos={395,140};resume(Later);say(screen,Cue::later);
            }break;
            case Later:resume(ResumeDig);break;
            case ResumeDig:if(after(2))pan(screen,PanRight,176);break;
            case PanRight:if(arrived(176))resume(Deep);break;
            case Deep:if(elapsed>=Clock::cycles(1)+Clock::delay(180)){
                effects.stop(sounds::effect0059);
                change(Bottom);
            }break;
            case Bottom:
                if(after(1)){resume(Found);say(screen,Cue::bottom);}
                break;
            case Found:change(Search,11);break;
            case Search:if(elapsed>=Clock::delay(40)){change(Wow,11);say(screen,Cue::wow);}break;
            case Wow:change(Inspect);break;
            case Inspect:if(after(3)){change(Shirt);say(screen,Cue::shirt);}break;
            case Shirt:resume(Size);say(screen,Cue::size);break;
            case Size:change(Pause);break;
            case Pause:if(after(5))change(Raise,7);break;
            case Raise:if(after(4))change(Lower,8);break;
            case Lower:if(after(4)){change(Explain);say(screen,Cue::refill);}break;
            case Explain:change(Fill,6);break;
            case Fill:if(after(7))change(Refill,2);break;
            case Refill:if(elapsed>=Clock::delay(120))pan(screen,PanAway,0);break;
            case PanAway:if(arrived(0))resume(BeforeCaption);break;
            case BeforeCaption:if(after(1)){resume(MuchLater);say(screen,Cue::muchLater);}break;
            case MuchLater:resume(BeforeReturn);break;
            case BeforeReturn:if(after(1))skip(screen,effects);break;
            case Return:if(arrived(176))resume(BeforeFinish);break;
            case BeforeFinish:if(after(1))change(Finish,8);break;
            case Finish:if(after(10))change(PutAway,7);break;
            case PutAway:if(after(7)){
                effects.stop(sounds::effect0060);
                complete=true;change(Idle);
            }break;
            case Idle:break;
        }
    }
    void draw(Screen& screen)const{
        using enum Phase;
        screen.palette=treasure::palette;
        screen.mask=treasure::foreground;
        screen.background(treasure::background,0);
        bool hole=phase>=Later&&phase<=BeforeReturn;
        // LS 200 activa los objetos 728 y 730 y la clase 21 del actor.
        // Las teselas aportan su propio plano de oclusión a la sala.
        if(hole){
            screen.tile(img730,{352,88},0);
            screen.tile(img728,{360,104},0);
        }
        bool normal=!usingShovel();
        auto pose=currentPose();
        // El último ciclo de espera ya tiene la boca cerrada y el texto borrado.
        const bool visible=!pages.empty()&&pages.current().duration>Clock::cycles(1);
        pose.render(screen,0,255,hole?1:0,normal&&visible,normal?&guybrush:nullptr);
        if(visible){
            bool caption=phase==Later||phase==MuchLater;
            const auto& text=pages.current().text;
            if(caption){
                int width=Screen::textWidth(departure::narrationFont,text);
                drawNarration(screen,text,{std::max(0,160-(width+1)/2),8},10);
            }else screen.actorSpeech(text,actor.pos,15);
        }
    }
};
}
