// Grabación y reproducción independiente de las entradas de tests/recorrido.cpp.
// Compilar solamente como herramienta de investigación. Ver recorrido_vga.md.
#define ISLA_RECORRIDO_VGA
#include "tests/recorrido.cpp"
#include "research/recorrido_vga_estado.hpp"
#include "engine/graphics/video_vga.hpp"

#include <charconv>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <set>
#include <unordered_map>

namespace recorrido_vga {
namespace fs=std::filesystem;
using Game=lookout::Coast;
using Read=lookout::InspectorRecorridoVga;

struct Event {
    int tick;
    std::string type;
    int a=0,b=0,c=0;
    std::string expected;
    std::uint64_t image=0;
};

// Huella de control de los dibujos solicitados por las pruebas.
std::uint64_t fingerprint(const isla::Screen& screen){
    std::uint64_t value=14695981039346656037ull;
    for(auto color:screen.pixels)value=(value^color)*1099511628211ull;
    return value;
}

std::vector<Event> events;
void observe(const Recorrido& route,const char* name,int a,int b,int c){
    auto& e=events.emplace_back(Event{route.ciclos,name,a,b,c});
    if(e.type=="draw")e.image=fingerprint(route.g.screen);
    else e.expected=Read::state(route.g,e.tick);
}

int integer(std::string_view word){
    int n=0;
    auto parsed=std::from_chars(word.data(),word.data()+word.size(),n);
    if(parsed.ec!=std::errc{}||parsed.ptr!=word.data()+word.size()||n<0)
        throw std::runtime_error("Se espera un número entero no negativo");
    return n;
}
struct Parameters {
    std::string route,order;
    fs::path output,input,directory;
    std::set<int> ticks,after,before;
    bool reload=false,indices=false;
    Parameters(int argc,char** argv){
        bool continuous=false;
        for(int i=1;i<argc;++i){
            std::string option=argv[i];
            auto value=[&](){
                if(++i==argc)throw std::runtime_error("Falta el valor para "+option);
                return argv[i];
            };
            if(option=="--ruta")route=value();
            else if(option=="--orden")order=value();
            else if(option=="--sin-recargas")continuous=true;
            else if(option=="--salida")output=value();
            else if(option=="--entrada")input=value();
            else if(option=="--fotogramas")directory=value();
            else if(option=="--tick")ticks.insert(integer(value()));
            else if(option=="--seq")after.insert(integer(value()));
            else if(option=="--previo")before.insert(integer(value()));
            else if(option=="--indices")indices=true;
            else throw std::runtime_error("Opción desconocida "+option);
        }
        if(route!="herman"&&route!="tripulacion")throw std::runtime_error("Usa --ruta herman o --ruta tripulacion");
        reload=!continuous&&!order.empty();
        if(order.empty())order=route=="herman"?"COM":"OMC";
        auto sorted=order;
        std::sort(sorted.begin(),sorted.end());
        if(sorted!="CMO")throw std::runtime_error("El orden debe ser una permutación de CMO");
        if(output.empty())throw std::runtime_error("Falta --salida");
        if(!input.empty()&&fs::absolute(input)==fs::absolute(output))throw std::runtime_error("Entrada y salida iguales");
        if(!ticks.empty()||!after.empty()||!before.empty()){
            if(directory.empty())throw std::runtime_error("Falta --fotogramas");
            fs::create_directories(directory);
        }
    }
};

// El motor VGA ya ha resuelto luces, texto y paletas en ARGB8888.
// Los índices opcionales enumeran los RGB exactos en orden de aparición.
void binary(const fs::path& path,const std::vector<unsigned char>& bytes){
    std::ofstream file;
    file.exceptions(std::ios::failbit|std::ios::badbit);
    file.open(path,std::ios::binary);
    file.write(reinterpret_cast<const char*>(bytes.data()),std::streamsize(bytes.size()));
    file.close();
}
void capture(Game& g,const Parameters& options,std::string name,int tick){
    const auto state=Read::state(g,tick);
    // Un dibujo de Isla puede centrar la cámara aunque aún no se haya
    // presentado la sala. Conservar también la memoria de las máscaras.
    auto original=std::make_unique<isla::Screen>(std::move(g.screen));
    g.draw();
    std::vector<unsigned char> pixels,indices,palette;
    std::unordered_map<unsigned,int> lookup;
    pixels.reserve(320*200*3);
    for(auto pixel:g.screen.pixels){
        const unsigned color=isla::displayVga(pixel)&0xffffff;
        unsigned char rgb[]={static_cast<unsigned char>(color>>16),
                             static_cast<unsigned char>(color>>8),static_cast<unsigned char>(color)};
        pixels.insert(pixels.end(),rgb,rgb+3);
        if(options.indices){
            auto [entry,fresh]=lookup.emplace(color,int(lookup.size()));
            if(fresh)palette.insert(palette.end(),rgb,rgb+3);
            indices.push_back(static_cast<unsigned char>(entry->second));
        }
    }
    auto& screen=g.screen;
    screen.pixels=original->pixels;
    screen.palette=original->palette;screen.mask=original->mask;
    screen.camera=original->camera;screen.mode4=original->mode4;
    screen.lights=original->lights;screen.roomColors=original->roomColors;
    screen.composed=std::move(original->composed);
    if(Read::state(g,tick)!=state)throw std::runtime_error("El dibujo opcional alteró el estado en "+name);
    binary(options.directory/(name+".rgb"),pixels);
    if(options.indices){
        if(lookup.size()>256)throw std::runtime_error("Más de 256 colores, disponible solo RGB para "+name);
        palette.resize(3*256);
        binary(options.directory/(name+".idx"),indices);
        binary(options.directory/(name+".pal"),palette);
    }
}

// La reproducción consume exclusivamente órdenes, marcas de sala y solicitudes
// de dibujo. Ninguna decisión de ruta ni estado serializado entra desde fuera.
void readCommands(const fs::path& input){
    std::ifstream in(input);
    if(!in)throw std::runtime_error("No se pudo leer la secuencia");
    std::string line;
    while(std::getline(in,line)){
        Event e{};
        std::istringstream row(line);
        std::string extra;
        if(!(row>>e.tick>>e.type>>e.a>>e.b>>e.c)||row>>extra||e.tick<0)
            throw std::runtime_error("Registro de control inválido");
        events.push_back(std::move(e));
    }
}

struct Replay {
    Parameters& options;
    std::unique_ptr<Game> game=std::make_unique<Game>();
    std::ofstream out;
    int tick=0,seq=0,loaded=0,saveId=0;
    std::string saved,previous;
    std::vector<std::pair<int,std::uint64_t>> draws;
    bool activeSave=false;
    void require(bool test,const std::string& message)const{
        if(!test)throw std::runtime_error(message+" en evento "+std::to_string(seq)
            +", paso "+std::to_string(tick)+", sala "+std::to_string(int(game->location)));
    }
    void frame(std::set<int>& wanted,int number,const char* prefix){
        if(!wanted.empty()&&wanted.erase(number))capture(*game,options,prefix+std::to_string(number),tick);
    }
    void stepTo(const Event& e){
        require(e.tick>=tick,"Tiempo no monótono");
        while(tick<e.tick){
            const auto room=game->location;
            if(e.type=="room"&&tick+1==e.tick){
                previous=Read::state(*game,tick);
                frame(options.before,seq,"before-");
            }
            game->step();
            ++tick;
            require(room==game->location||(e.type=="room"&&tick==e.tick),"Transición no registrada");
            frame(options.ticks,tick,"tick-");
        }
    }
    void apply(const Event& e,bool changesRoom){
        stepTo(e);
        const auto& type=e.type;
        if(type=="draw"){
            game->draw();
            const auto hash=fingerprint(game->screen);
            require(!e.image||e.image==hash,"Dibujo distinto al del recorrido de prueba");
            draws.emplace_back(tick,hash);
            return;
        }
        frame(options.before,seq,"before-");
        if(changesRoom)frame(options.before,seq+1,"before-");
        const auto room=game->location;
        std::string before=type=="room"?std::move(previous):Read::state(*game,tick);
        require(!before.empty(),"Falta el estado previo a la transición");
        out<<"{\"v\":1,\"seq\":"<<seq<<",\"tick\":"<<tick<<",\"type\":\""<<type<<"\",\"draws\":[";
        Comma comma;
        for(auto [at,hash]:draws)out<<comma()<<'['<<at<<",\""<<hash<<"\"]";
        draws.clear();
        out<<']';
        if(type=="start"||type=="end"){
            out<<",\"route\":\""<<options.route<<"\",\"order\":\""<<options.order
               <<"\",\"reloads\":"<<(options.reload?"true":"false");
            if(type=="end"){
                require(game->landing.atlas.wedding.finale.stage==lookout::departure::Finale::Complete,"Falta el final");
                require(game->landing.atlas.wedding.finale.crewStranded==(options.route=="herman"),"Desenlace incorrecto");
            }
        }else if(type=="key"){
            require(e.a>=32&&e.a<=126,"Tecla fuera de rango");
            out<<",\"key\":"<<json(std::u32string(1,char32_t(e.a)));
            game->key(char(e.a));
        }else if(type=="click"||type=="cursor"){
            require(e.a>=0&&e.a<320&&e.b>=0&&e.b<200,"Posición fuera de pantalla");
            out<<",\"x\":"<<e.a<<",\"y\":"<<e.b<<",\"world_x\":"<<e.a+game->screen.camera
               <<",\"target\":"<<Read::target(*game,e.a,e.b);
            if(type=="click"){
                out<<",\"button\":\""<<(e.c?"right":"left")<<'"';
                game->click({e.a,e.b},e.c!=0);
            }else game->actions.cursor={e.a,e.b};
        }else if(type=="skip")game->skip();
        else if(type=="save"||type=="load"){
            if(type=="save"){
                saved=lookout::saveGame(*game);
                ++saveId;
                activeSave=e.a!=0;
                require(!saved.empty()==bool(e.b),"Resultado de guardado distinto");
            }else{
                require(!saved.empty()&&bool(e.a)==activeSave,"Guardado previo incorrecto");
                auto copy=lookout::loadGame(saved);
                require(bool(copy)&&e.b,"Fallo de restauración");
                if(e.a){game=std::move(copy);++loaded;}
                saved.clear();
            }
            out<<",\"save_id\":"<<saveId<<",\"apply\":"<<(e.a?"true":"false")
               <<",\"ok\":"<<(e.b?"true":"false");
        }else require(type=="room","Entrada desconocida");
        const std::string after=Read::state(*game,tick);
        require(e.expected.empty()||after==e.expected,"Estado distinto al observado en las pruebas");
        out<<",\"before\":"<<before<<",\"after\":"<<after<<"}\n";
        if(room!=game->location)previous=std::move(before);
        else previous.clear();
        frame(options.after,seq,"after-");
        ++seq;
    }
    explicit Replay(Parameters& p):options(p){}
    void run(){
        require(!events.empty()&&events.front().type=="start"&&events.front().tick==0
                &&events.back().type=="end","Falta el inicio o final de la ruta");
        if(options.output.has_parent_path())fs::create_directories(options.output.parent_path());
        out.exceptions(std::ios::failbit|std::ios::badbit);
        out.open(options.output,std::ios::binary);
        frame(options.ticks,0,"tick-");
        for(size_t i=0;i<events.size();++i){
            const auto& e=events[i];
            const bool changesRoom=i+1<events.size()&&events[i+1].type=="room"&&events[i+1].tick==e.tick;
            apply(e,changesRoom);
        }
        require(loaded==(options.reload?3:0),"Cantidad de recargas no prevista");
        require(options.after.empty()&&options.before.empty()&&options.ticks.empty(),"Fotograma solicitado fuera de la ruta");
        out.close();
        std::cout<<"JSONL "<<seq<<" pasos "<<tick<<" recargas "<<loaded<<'\n';
    }
};
}

int main(int argc,char** argv){
    using namespace recorrido_vga;
    try{
        Parameters options(argc,argv);
        if(options.input.empty()){
            Recorrido::observador=observe;
            jugar(options.route=="herman",options.order,options.reload);
            Recorrido::observador=nullptr;
        }else readCommands(options.input);
        Replay(options).run();
        return 0;
    }catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}
}
