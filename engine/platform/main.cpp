#define SDL_MAIN_USE_CALLBACKS 1
#include <SDL3/SDL.h>
#include <SDL3/SDL_main.h>
#include "game/debug_menu.hpp"
#include "game/cinematics/prologo.hpp"
#include "game/prueba_salas.hpp"
#include "engine/savegames/storage.hpp"
#include "engine/platform/audio.hpp"
#include "engine/graphics/notice.hpp"
#ifdef ISLA_HD
#include "game/detalle.hpp"
#endif
#include <memory>

struct Application {
    SDL_Window* window=nullptr;
    SDL_Renderer* renderer=nullptr;
    SDL_Texture* frame=nullptr;
#ifdef ISLA_HD
    std::unique_ptr<lookout::Pilot> pilot;
    SDL_Texture* large=nullptr;
    bool high=false;
    bool setDetail(bool enable){
        if(enable&&!pilot)return false;
        if(enable&&!large){
            large=SDL_CreateTexture(renderer,SDL_PIXELFORMAT_ARGB8888,SDL_TEXTUREACCESS_STREAMING,
                                    lookout::Pilot::width,lookout::Pilot::height);
            if(!large||!SDL_SetTextureScaleMode(large,SDL_SCALEMODE_NEAREST))return false;
        }
#ifdef __EMSCRIPTEN__
        if(!SDL_SetWindowSize(window,enable?1280:960,enable?800:600))return false;
#endif
        high=enable;
        output.setTavernMix(enable);
        return true;
    }
    bool loadDetail(std::span<const isla::Byte> bytes){
        auto candidate=std::make_unique<lookout::Pilot>();
        if(!candidate->initialize(bytes))return false;
        output.loadTavern(std::move(candidate->band));
        pilot=std::move(candidate);
        last=SDL_GetTicks();
        return setDetail(true);
    }
#ifndef __EMSCRIPTEN__
    void toggleDetail(){
        if(pilot){setDetail(!high);return;}
        const char* dir=SDL_GetBasePath();
        size_t length=0;
        void* data=SDL_LoadFile((std::string(dir?dir:"")+"isla.hd").c_str(),&length);
        bool ok=data&&loadDetail({static_cast<const isla::Byte*>(data),length});
        SDL_free(data);
        if(!ok)notify(U"No se pudo cargar isla.hd.");
    }
#endif
#endif
    std::unique_ptr<lookout::Coast> scene=std::make_unique<lookout::Coast>();
    Uint64 last=0;
    Uint64 elapsed=0;
    bool paused=false;
    bool smokeTest=false;
    bool reduceFlashes=false;
    isla::audio::Output output;
    bool muted=false;
    std::u32string status;
    Uint64 until=0;
    isla::StatusBand band;
    isla::Point pendingPoint{};
    bool pendingClick=false,secondary=false;
    isla::Point clickPosition(const SDL_Event& event)const{
        float x,y;
        if(event.type==SDL_EVENT_FINGER_DOWN){
            int w,h;
            SDL_GetWindowSize(window,&w,&h);
            x=event.tfinger.x*w;y=event.tfinger.y*h;
        }else{x=event.button.x;y=event.button.y;}
        SDL_RenderCoordinatesFromWindow(renderer,x,y,&x,&y);
        return {int(x),int(y)};
    }
    void endBand(){
        if(!band.active())return;
        band.close();
        last=SDL_GetTicks();
        if(pendingClick&&!paused)scene->click(pendingPoint,secondary);
        pendingClick=false;
    }
    void notify(std::u32string text){
        status=std::move(text);
        until=SDL_GetTicks()+2400;
    }
    lookout::debug::Navigator debug;
    lookout::workshop::Preview preview;
    lookout::prologue::Opening intro;
    isla::Screen introFrame{lookout::prologue::palette,lookout::prologue::foreground,lookout::font};
    bool presenting()const{return intro.active();}
    // Sala 96, LS 200. Ocultar el cursor solo sobre la cartela (0002–001E).
    bool chapterCursorHidden=false;
    void updateCursor(){
        bool hide=scene->location==lookout::Location::Chapter&&!paused&&!debug.open&&
                  !preview.active()&&!presenting()&&SDL_GetMouseFocus()==window&&SDL_GetKeyboardFocus()==window;
        if(hide){
            float x,y;
            SDL_GetMouseState(&x,&y);
            hide=SDL_RenderCoordinatesFromWindow(renderer,x,y,&x,&y)&&
                 x>=0&&y>=0&&x<isla::Screen::width&&y<isla::Screen::height;
        }
        if(hide!=chapterCursorHidden&&(hide?SDL_HideCursor():SDL_ShowCursor()))
            chapterCursorHidden=hide;
    }
    isla::audio::Effects introEffects;
    isla::audio::Output::Playback savedMusic;
    void finishIntro(){
        intro.stop();
        output.exchange(savedMusic);
        savedMusic={};
        last=SDL_GetTicks();
    }
    void presentation(){
        endBand();
        if(presenting()){finishIntro();return;}
        if(debug.open||preview.active())return;
        output.exchange(savedMusic);
        intro.start();
        until=0;last=SDL_GetTicks();
    }
    void testRoom(){
        if(presenting())finishIntro();
        if(debug.open)return;
        if(preview.active())preview.close();
        else preview.open();
        until=0;last=SDL_GetTicks();
    }
    void toggle(){endBand();if(presenting())finishIntro();if(preview.active())return;debug.inspector.reset();debug.inventory=false;debug.open=!debug.open;debug.error=false;until=0;last=SDL_GetTicks();}
    void select(int item){
        if(item<0)return;
        if(item==debug.inspectButton)debug.inspect(*scene);
        else if(item==debug.previousPage||item==debug.nextPage){
            if(debug.inspector)debug.inspector->move(item==debug.previousPage?-1:1);
        }
        else if(item==24){
            auto& s=scene->screen;
            if(s.lights)s.lights=0;
            else s.resetLights();
        }
        else if(item==23)debug.mode4=!debug.mode4;
        else if(item==15)debug.changePanel();
        else if(item<7&&debug.inventory&&debug.active())lookout::debug::grant(*scene,item);
        else if(item<6)debug.jump(scene,paused,debug.tab*6+item);
        else if((item>=18&&item<=22)||(item>=6&&item<15)){debug.tab=item>=18?item-9:item-6;debug.row=0;}
        else if(item==17)toggle();
        else debug.resume(scene,paused);
        last=SDL_GetTicks();
        until=0;
    }
    void adjustText(int direction){
        if(presenting()||debug.open||preview.active())return;
        if(band.version()){endBand();return;}
        isla::TextSpeed::change(direction);
        band.speed(isla::TextSpeed::level(),SDL_GetTicks());
    }
    void save(){
        endBand();
        if(presenting())return;
        if(debug.open||preview.active())return;
        auto data=lookout::saveGame(*scene);
        if(data.empty())notify(U"Guarda al terminar el diálogo o el paseo.");
        else if(debug.active()){debug.slot=data;notify(U"Debug: guardado temporal.");}
        else notify(isla::storage::write(data)?U"Partida guardada.":U"No se pudo guardar.");
    }
    void load(){
        endBand();
        if(presenting())finishIntro();
        if(debug.open||preview.active())return;
        auto saved=lookout::loadGame(debug.active()?debug.slot:isla::storage::read());
        if(!saved){notify(U"No hay partida válida.");return;}
        scene=std::move(saved);
        paused=false;
        notify(U"Partida cargada.");
    }
    ~Application(){
        if(chapterCursorHidden)SDL_ShowCursor();
#ifdef ISLA_HD
        SDL_DestroyTexture(large);
#endif
        SDL_DestroyTexture(frame);
        SDL_DestroyRenderer(renderer);
        SDL_DestroyWindow(window);
    }
};
#ifdef __EMSCRIPTEN__
static Application* live=nullptr;
#ifdef ISLA_HD
extern "C" EMSCRIPTEN_KEEPALIVE int set_detail(int enabled){
    return live&&live->setDetail(enabled!=0);
}
extern "C" EMSCRIPTEN_KEEPALIVE int load_detail(const isla::Byte* data,unsigned length){
    return live&&data&&live->loadDetail({data,length});
}
#endif
extern "C" EMSCRIPTEN_KEEPALIVE int text_speed(int direction){
    if(live&&direction)live->adjustText(direction);
    return isla::TextSpeed::level();
}
extern "C" EMSCRIPTEN_KEEPALIVE int prologue_active(){return live&&live->presenting();}
extern "C" EMSCRIPTEN_KEEPALIVE void prologue_toggle(){if(live)live->presentation();}
extern "C" EMSCRIPTEN_KEEPALIVE int room_count(){return int(lookout::workshop::rooms.size());}
extern "C" EMSCRIPTEN_KEEPALIVE void room_test(){if(live)live->testRoom();}
extern "C" EMSCRIPTEN_KEEPALIVE void debug_menu(){if(live)live->toggle();}
extern "C" EMSCRIPTEN_KEEPALIVE void save_slot(){if(live)live->save();}
extern "C" EMSCRIPTEN_KEEPALIVE void load_slot(){if(live)live->load();}
extern "C" EMSCRIPTEN_KEEPALIVE int music_status(){
    if(!live||!live->output.available())return 0;
    if(live->muted)return 1;
    if(live->intro.active())return live->output.playing()?4:3;
    if(live->paused||live->debug.open||live->preview.active())return 2;
    return live->output.playing()?4:3;
}
extern "C" EMSCRIPTEN_KEEPALIVE int toggle_music(){
    if(!live)return 0;
    live->muted=!live->muted;
    return !live->muted;
}
#endif
SDL_AppResult SDL_AppInit(void** state,int argc,char** argv){
    auto* app=new Application();
    *state=app;
#ifdef __EMSCRIPTEN__
    live=app;
    app->reduceFlashes=EM_ASM_INT({return window.matchMedia("(prefers-reduced-motion: reduce)").matches?1:0;})!=0;
#endif
    for(int i=1;i<argc;++i)
        if(std::string_view(argv[i])=="--reduce-flashes")app->reduceFlashes=true;
    app->smokeTest=argc>1&&std::string_view(argv[1])=="--smoke-test";
    SDL_SetHint(SDL_HINT_TOUCH_MOUSE_EVENTS,"0");
    if(!SDL_Init(SDL_INIT_VIDEO)
        ||!SDL_CreateWindowAndRenderer("Isla | Mirador",960,600,SDL_WINDOW_RESIZABLE,&app->window,&app->renderer)
        ||!SDL_SetRenderLogicalPresentation(app->renderer,320,200,SDL_LOGICAL_PRESENTATION_LETTERBOX))
        return SDL_APP_FAILURE;
    app->frame=SDL_CreateTexture(app->renderer,SDL_PIXELFORMAT_ARGB8888,SDL_TEXTUREACCESS_STREAMING,320,200);
    if(!app->frame||!SDL_SetTextureScaleMode(app->frame,SDL_SCALEMODE_NEAREST))return SDL_APP_FAILURE;
#if defined(ISLA_HD) && !defined(__EMSCRIPTEN__)
    for(int i=1;i<argc;++i)if(std::string_view(argv[i])=="--hd")app->toggleDetail();
#endif
    if(!app->smokeTest&&!app->output.open())SDL_Log("Audio: %s",SDL_GetError());
    for(int i=1;i<argc;++i)
        if(std::string_view(argv[i])=="--prologue"){
            app->presentation();
            break;
        }
    app->last=SDL_GetTicks();
    return SDL_APP_CONTINUE;
}
SDL_AppResult SDL_AppEvent(void* state,SDL_Event* event){
    auto& app=*static_cast<Application*>(state);
    if(event->type==SDL_EVENT_QUIT)return SDL_APP_SUCCESS;
    if(app.band.active()){
        if(event->type==SDL_EVENT_MOUSE_BUTTON_DOWN||event->type==SDL_EVENT_FINGER_DOWN){
            if(app.band.version())app.endBand();
            else{
                app.pendingPoint=app.clickPosition(*event);
                app.pendingClick=true;
                app.secondary=event->type==SDL_EVENT_MOUSE_BUTTON_DOWN&&event->button.button==SDL_BUTTON_RIGHT;
            }
            return SDL_APP_CONTINUE;
        }
        if(event->type!=SDL_EVENT_KEY_DOWN||event->key.repeat)return SDL_APP_CONTINUE;
        auto code=event->key.scancode;
        if(code>=SDL_SCANCODE_LCTRL&&code<=SDL_SCANCODE_RGUI)return SDL_APP_CONTINUE;
        bool consume=app.band.version();
        app.endBand();
        if(consume)return SDL_APP_CONTINUE;
    }
#if defined(ISLA_HD) && !defined(__EMSCRIPTEN__)
    if(event->type==SDL_EVENT_KEY_DOWN&&!event->key.repeat&&event->key.key==SDLK_F5){
        app.toggleDetail();return SDL_APP_CONTINUE;
    }
#endif
    if(event->type==SDL_EVENT_KEY_DOWN&&!event->key.repeat&&event->key.key==SDLK_F6){
        app.presentation();return SDL_APP_CONTINUE;
    }
    if(app.intro.active()){
        if(event->type==SDL_EVENT_KEY_DOWN&&!event->key.repeat&&event->key.key==SDLK_M)
            app.muted=!app.muted;
        else if((event->type==SDL_EVENT_KEY_DOWN&&!event->key.repeat)||
                event->type==SDL_EVENT_MOUSE_BUTTON_DOWN||event->type==SDL_EVENT_FINGER_DOWN)
            app.finishIntro();
        return SDL_APP_CONTINUE;
    }
    if(event->type==SDL_EVENT_KEY_DOWN&&!event->key.repeat){
        auto key=event->key.key;
        auto& menu=app.debug;
        if(key==SDLK_F7){app.testRoom();return SDL_APP_CONTINUE;}
        if(app.preview.active()){
            if(key==SDLK_I||(app.preview.inspecting&&key==SDLK_ESCAPE)){
                app.preview.inspect();return SDL_APP_CONTINUE;
            }
            if(key==SDLK_LEFT||key==SDLK_RIGHT)app.preview.turn(key==SDLK_LEFT?-1:1);
            if(app.preview.inspecting)return SDL_APP_CONTINUE;
            if(key==SDLK_ESCAPE){
                if(app.preview.speaker)app.preview.finish();
                else app.testRoom();
            }
            if(key==SDLK_RETURN||key==SDLK_SPACE)app.preview.advance();
            if(key>=SDLK_1&&key<=SDLK_4)app.preview.choose(int(key-SDLK_1));
            return SDL_APP_CONTINUE;
        }
        if(key==SDLK_F8){app.toggle();return SDL_APP_CONTINUE;}
        if(key==SDLK_F9&&menu.active()){app.select(16);return SDL_APP_CONTINUE;}
        if(menu.open&&key==SDLK_V){app.select(menu.inspectButton);return SDL_APP_CONTINUE;}
        if(menu.open&&menu.inspector){
            if(key==SDLK_ESCAPE)app.select(menu.inspectButton);
            else if(key==SDLK_LEFT||key==SDLK_UP)app.select(menu.previousPage);
            else if(key==SDLK_RIGHT||key==SDLK_DOWN)app.select(menu.nextPage);
            return SDL_APP_CONTINUE;
        }
        if(key==SDLK_I&&menu.active()){
            if(!menu.open)app.toggle();
            app.select(15);
            return SDL_APP_CONTINUE;
        }
        if(menu.open){
            int count=menu.inventory?int(lookout::debug::grants(*app.scene).size()):menu.count();
            if(key==SDLK_L)app.select(24);
            else if(key==SDLK_C)app.select(23);
            else if(key==SDLK_ESCAPE)app.toggle();
            else if(menu.inventory&&(key==SDLK_LEFT||key==SDLK_RIGHT))app.select(15);
            else if(key==SDLK_LEFT||key==SDLK_RIGHT){
                int tab=(menu.tab+(key==SDLK_LEFT?menu.tabs-1:1))%menu.tabs;
                app.select(tab>=9?tab+9:6+tab);
            }
            else if(key==SDLK_UP||key==SDLK_DOWN)menu.row=(menu.row+(key==SDLK_UP?count-1:1))%count;
            else if(key==SDLK_RETURN)app.select(menu.row);
            else if(key>=SDLK_1&&key<=(menu.inventory?SDLK_7:SDLK_6))app.select(int(key-SDLK_1));
            return SDL_APP_CONTINUE;
        }
        // SC 20 consume el código de control 22 y muestra la cadena 28 de SC 1.
        if(key==SDLK_V&&(event->key.mod&SDL_KMOD_CTRL)){
            app.band.showVersion();
            return SDL_APP_CONTINUE;
        }
#ifndef __EMSCRIPTEN__
        if(!(event->key.mod&(SDL_KMOD_CTRL|SDL_KMOD_ALT|SDL_KMOD_GUI))){
            auto symbol=SDL_GetKeyFromScancode(event->key.scancode,event->key.mod,false);
            if(symbol==SDLK_PLUS||key==SDLK_KP_PLUS||symbol==SDLK_MINUS||key==SDLK_KP_MINUS){
                app.adjustText(symbol==SDLK_PLUS||key==SDLK_KP_PLUS?1:-1);
                return SDL_APP_CONTINUE;
            }
        }
#endif
        switch(key){
#ifndef __EMSCRIPTEN__
        case SDLK_M:app.muted=!app.muted;app.notify(app.muted?U"Audio desactivado":U"Audio activado");break;
#endif
        case SDLK_F2:app.save();break;
        case SDLK_F4:app.load();break;
        case SDLK_ESCAPE:app.scene->skip();break;
        case SDLK_R:if(menu.active()){menu.jump(app.scene,app.paused,menu.current);break;}app.scene=std::make_unique<lookout::Coast>();app.paused=false;break;
        case SDLK_SPACE:app.paused=!app.paused;break;
        case SDLK_RETURN:if(!app.paused)app.scene->click({-1,-1});break;
        default:if(!app.paused&&event->key.key<128)app.scene->key(char(event->key.key));break;
        }
    }
    if(!app.preview.active()&&event->type==SDL_EVENT_MOUSE_MOTION){
        float x,y;
        SDL_RenderCoordinatesFromWindow(app.renderer,event->motion.x,event->motion.y,&x,&y);
        if(app.debug.open){
            int item=app.debug.hit({int(x),int(y)});
            int count=app.debug.inventory?int(lookout::debug::grants(*app.scene).size()):app.debug.count();
            if(item>=0&&item<count)app.debug.row=item;
        }else app.scene->actions.cursor={int(x),int(y)};
    }
    if((app.preview.active()||!app.paused||app.debug.open||app.debug.active())&&(event->type==SDL_EVENT_MOUSE_BUTTON_DOWN||event->type==SDL_EVENT_FINGER_DOWN)){
        auto p=app.clickPosition(*event);
        if(app.preview.active())app.preview.click(p);
        else if(app.debug.open)app.select(app.debug.hit(p));
        else if(app.debug.active()&&p.x>=270&&p.x<320&&p.y>=0&&p.y<11)app.toggle();
        else if(!app.paused)app.scene->click(p,event->type==SDL_EVENT_MOUSE_BUTTON_DOWN&&event->button.button==SDL_BUTTON_RIGHT);
    }
    return SDL_APP_CONTINUE;
}
SDL_AppResult SDL_AppIterate(void* state){
    auto& app=*static_cast<Application*>(state);
    auto now=SDL_GetTicks();
    if(app.band.elapsed(now)){app.endBand();now=app.last;}
    if(!app.band.active()&&(app.presenting()||app.preview.active()||(!app.paused&&!app.debug.open)))
        app.elapsed+=std::min<Uint64>(now-app.last,250)*30;
    app.last=now;
    while(app.elapsed>=1000){
        if(app.intro.active()){
            app.intro.step();
            if(!app.intro.active())app.finishIntro();
        }else if(app.preview.active())app.preview.step();
        else app.scene->step();
        app.elapsed-=1000;
    }
    app.updateCursor();
    if(app.intro.active())
        app.output.update(&lookout::prologue::theme,app.introEffects,false,app.muted,
                          app.intro.tick*(isla::audio::sampleRate/30));
    else app.output.update(app.scene->music(),app.scene->effects,app.paused||app.debug.open||app.preview.active(),app.muted,app.scene->musicOffset());
    app.scene->screen.mode4=app.introFrame.mode4=app.debug.mode4;
#ifdef ISLA_HD
    auto* detail=app.high?app.pilot.get():nullptr;
    if(detail)detail->reset();
    app.scene->screen.detail=app.introFrame.detail=detail;
#endif
    if(app.intro.active())app.intro.draw(app.introFrame,app.reduceFlashes);
    else if(app.preview.active())app.preview.draw();
    else if(!app.debug.open){
        app.scene->crossing.reduceFlashes=app.reduceFlashes;
        app.scene->draw();
    }
    if(now<app.until){
        auto& surface=app.scene->screen;
        surface.fillRows(0,12,0xff000000);
        surface.label(app.status,{4,2},15);
    }
    app.band.draw(app.scene->screen);
    if(!app.presenting()&&!app.preview.active()&&(app.debug.open||app.debug.active()))app.debug.draw(*app.scene);
    auto& screen=app.intro.active()?app.introFrame:app.preview.active()?app.preview.screen:app.scene->screen;
    SDL_Texture* display=app.frame;
    const isla::Color* pixels=screen.pixels.data();
    int pitch=isla::Screen::width;
#ifdef ISLA_HD
    if(detail){
        display=app.large;
        pixels=detail->present(screen);
        pitch=lookout::Pilot::width;
    }
    app.scene->screen.detail=app.introFrame.detail=nullptr;
#endif
    if(!SDL_UpdateTexture(display,nullptr,pixels,pitch*int(sizeof(isla::Color)))||
       !SDL_RenderClear(app.renderer)||
       !SDL_RenderTexture(app.renderer,display,nullptr,nullptr)||
       !SDL_RenderPresent(app.renderer))return SDL_APP_FAILURE;
    if(app.smokeTest)return SDL_APP_SUCCESS;
#ifndef __EMSCRIPTEN__
    SDL_Delay(8);
#endif
    return SDL_APP_CONTINUE;
}
void SDL_AppQuit(void* state,SDL_AppResult result){
#ifdef __EMSCRIPTEN__
    live=nullptr;
#endif
    if(result==SDL_APP_FAILURE)SDL_Log("Error: %s",SDL_GetError());
    delete static_cast<Application*>(state);
}
