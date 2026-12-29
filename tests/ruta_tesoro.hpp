#pragma once
#include "ruta_callejon.hpp"

static void rutaCompras(Recorrido& r){
    using L=lookout::Location;
    auto& g=r.g;
    auto walk=[&](int x,int y,bool right=false,int ticks=240){
        r.click(x,y,right);r.run(ticks);
    };
    walk(66,124,false,560);
    r.check(g.location==L::Dock,"Volver al muelle con el dinero del circo");
    for(int i=0;i<5&&g.screen.camera<688;++i)walk(305,138);
    walk(309,96);
    r.check(g.location==L::Street,"Entrar en el pueblo");
    walk(164,93,true,600);
    r.check(g.vendor.options(g.purse).size()==4,"Hablar con el vendedor del mapa");
    r.key('4');
    for(int i=0;i<4000&&g.vendor.options(g.purse).empty();++i)r.step();
    r.check(g.vendor.options(g.purse).size()==3,"Esperar el precio del mapa");
    r.key('2');r.run(1100);
    r.check(g.vendor.owns&&g.purse.balance==378,"Comprar el mapa");
    r.click(270,155);r.run(1000);
    r.check(g.vendor.viewing,"Consultar las instrucciones del mapa");
    r.click(180,45);r.run(15);
    walk(25,132);
    r.world(160,72);r.run(240);
    r.check(g.location==L::HighStreet,"Subir al arco");
    if(r.alterna)rutaCallejon(r);
    walk(188,111,true);walk(188,111);
    r.check(g.location==L::Store,"Entrar en la tienda");
    auto buy=[&](int x,int y){
        r.key('p');walk(x,y);
        if(g.shop.away)walk(268,117,true,1200);
        else walk(290,110,true,900);
        r.key('1');r.run(900);
        r.key('1');r.run(900);
        auto more=g.shop.options(g.purse);
        r.check(!more.empty()&&more.back()==lookout::store::Cue::browse,"Volver al menú tras pagar");
        r.key('0'+int(more.size()));r.run(450);
        r.check(!g.shop.active(),"Terminar las compras");
    };
    buy(143,60);
    r.check(g.shop.spade.paid&&g.purse.balance==303,"Pagar la pala");
    buy(226,95);
    r.check(g.shop.blade.paid&&g.purse.balance==203,"Pagar la espada");
    if(!g.shop.open)walk(75,109,true);
    walk(75,109);
    r.check(g.location==L::HighStreet,"Salir de la tienda");
    walk(300,112);walk(299,130);
    if(g.screen.camera<145)walk(313,132);
    r.world(437,85);r.run(320);
    r.check(g.location==L::Dock,"Salir del pueblo");
    for(int i=0;i<8&&g.location==L::Dock&&g.screen.camera>0;++i)walk(10,137);
    if(g.location==L::Dock)walk(15,75,false,480);
    r.check(g.location==L::Lookout,"Subir al mirador con la pala");
    r.click(300,72);
    for(int i=0;i<500&&g.location==L::Lookout;++i)r.step();
    r.check(g.location==L::Island,"Salir al mapa con la pala y la espada");
}

static void rutaTesoro(Recorrido& r){
    using L=lookout::Location;
    auto& g=r.g;
    auto walk=[&](int x,int y,bool right=false,int ticks=240){
        r.click(x,y,right);r.run(ticks);
    };
    if(r.alterna){r.melee(70,87);r.run(500);}
    else walk(70,87,false,500);
    r.check(g.location==L::ForkTrail,"Entrar en el bosque");
    auto trail=[&](int object,int destination){
        auto& current=*g.forest.get(int(g.location)).room;
        for(auto& o:current.objects)if(o.id==object){
            walk(o.origin.x+o.size.x/2,o.origin.y+o.size.y/2,false,280);
            if(int(g.location)!=destination)std::fprintf(stderr,"Salida %d, destino esperado %d\n",object,destination);
            r.check(int(g.location)==destination,"Seguir el camino del mapa");
            return;
        }
        r.check(false,"Localizar el sendero del bosque");
    };
    trail(666,215);
    r.key('p');trail(659,215);
    r.check(g.forest.petal,"Recoger el pétalo para los perros");
    trail(669,220);
    if(r.alterna){
        // Comprobar el destino de cada clic, incluso al desandar el camino.
        // Ambos lados del barranco de 207 tienen salidas diferentes.
        auto explorar=[&](std::initializer_list<int> destinos){
            for(int destino:destinos){
                const auto& salidas=g.forest.get(int(g.location)).exits;
                auto salida=std::find_if(salidas.begin(),salidas.end(),
                    [&](auto& s){return s.destination==destino;});
                r.check(salida!=salidas.end(),"Encontrar la salida desde esta orilla");
                trail(salida->id,destino);
            }
        };
        explorar({215,218,85});
        r.melee(70,87);r.run(500);
        r.check(g.location==L::ForkTrail,"Regresar al bosque tras salir al mapa");
        explorar({215,220,210,214,208,219,207,219,208,214,210,220});
        explorar({213,205,217,209,217,205,202,203,215,220,213,220});
        explorar({213,205,213,212,213,212,204,212,204,211,204,211});
        explorar({216,211,216,201,216,201,206,201,64});
    }else{
        trail(668,213);trail(669,212);trail(666,207);
        trail(668,212);trail(668,204);trail(666,211);trail(666,207);
        trail(666,211);trail(668,216);trail(669,201);trail(669,206);
        trail(668,201);trail(666,64);
    }
    walk(300,110);
    r.click(270,175);r.world(392,110);r.run(3500);
    r.check(g.barTalk.memory.trials[2]==lookout::tavern::Progress::Acquired,"Desenterrar el tesoro");
    for(int i=0;i<5&&g.screen.camera>90;++i)walk(32,120);
    r.world(119,50);
    for(int i=0;i<300&&g.location!=L::Island;++i)r.step();
    r.check(g.location==L::Island&&g.purse.balance==(r.alterna?173:203),"Volver al mapa tras excavar");
    for(int t=0;t<320&&(!g.hero.path.empty()||g.housePath.moving());++t)r.step();
    auto saved=r.guardar();
    r.check(!saved.empty(),"Guardar en el mapa después de excavar");
    auto copy=r.cargar(saved);
    r.check(copy&&copy->forest.petal&&copy->shop.blade.paid&&copy->excavation.complete&&
            copy->carla.hasShirt(copy->barTalk.memory)==r.alterna,"Restaurar las pruebas superadas tras excavar");
}
