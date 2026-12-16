#pragma once
#include <string>
#ifdef __EMSCRIPTEN__
#include <emscripten.h>
#else
#include <SDL3/SDL.h>
#endif

namespace isla::storage {
#ifdef __EMSCRIPTEN__
EM_JS(int, writeWeb, (const char* text), {
    try { localStorage.setItem('isla.coast.save',UTF8ToString(text)); return 1; }
    catch(e){ return 0; }
});
EM_JS(int, readWeb, (char* buffer,int capacity), {
    try {
        const s=localStorage.getItem('isla.coast.save');
        if(!s||lengthBytesUTF8(s)>=capacity)return 0;
        stringToUTF8(s,buffer,capacity);
        return 1;
    } catch(e){ return 0; }
});
inline bool write(const std::string& data){return writeWeb(data.c_str())!=0;}
inline std::string read(){
    char buf[4096]{};
    return readWeb(buf,sizeof(buf))?std::string(buf):std::string();
}
#else
inline std::string file(){
    char* path=SDL_GetPrefPath("Isla","Costa");
    if(!path)return {};
    std::string result=std::string(path)+"partida.txt";
    SDL_free(path);
    return result;
}
inline bool write(const std::string& data){
    auto path=file();
    if(path.empty())return false;
    auto tmp=path+".nuevo";
    return SDL_SaveFile(tmp.c_str(),data.data(),data.size())&&SDL_RenamePath(tmp.c_str(),path.c_str());
}
inline std::string read(){
    auto path=file();
    if(path.empty())return {};
    size_t n=0;
    void* buf=SDL_LoadFile(path.c_str(),&n);
    if(!buf)return {};
    std::string data(static_cast<const char*>(buf),n);
    SDL_free(buf);
    return data;
}
#endif
}
