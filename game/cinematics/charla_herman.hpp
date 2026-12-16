#pragma once
#include "game/cinematics/raiz.hpp"

namespace lookout::departure {
// SC 92. Las visitas comparten las preguntas desde 0727.
struct HermanTalk {
    enum Menu { View, Introduction, Common };
    enum Flag { Lost=1, Neighbours=2, Rescue=4, Loan=8, Trousers=16, Refused=32 };
    bool active=false,immediateExit=false;
    Location place=Location::Summit;
    Menu menu=View;
    int encounters=0,memory=0; // Var 260 y bits 368 a 373.
    bool fortMet=false,firstFort=false; // Bit 362 y menú de esta visita.
    bool met=false; // Bit 380, se borra al salir de la sala.
    bool picker=false,key=false,sanctuary=false; // Objetos 321 y 277, bit 561.

    static void say(Dialogue& d,const std::string& id,int actor=7){
        RootReturn::page(d,"herman"+id,actor);
    }
    void begin(Dialogue& d,Location room,bool shipLost=false){
        if(active)return;
        active=true;
        immediateExit=false;
        if(met&&place==room){menu=Common;return;}
        place=room;
        met=true;
        menu=View;
        if(place==Location::Fort){
            firstFort=!fortMet;fortMet=true;
        }else if(remoteBeach(place)){
            if(place==Location::NorthBeach||shipLost)say(d,"02A0");
            else{say(d,"025B");say(d,"0286");}
            say(d,"02D5");
        }else if(place==Location::Pond){say(d,"00D7");say(d,"0113");}
        else if(place==Location::Plaza){say(d,"0155");say(d,"0184");}
        else{say(d,"0050");say(d,"0073");}
        // 0771: si ya tiene el recogedor, se omite la despedida breve.
        if(!encounters&&picker)encounters=1;
    }
    void leave(bool immediate){
        active=false;
        immediateExit=immediate;
    }
    std::vector<std::string> topics()const{
        if(!active)return {};
        if(menu==View){
            if(place==Location::Fort){
                if(firstFort)return {"0486","04EF","0727"};
                return {"052F","0592","0727"};
            }
            if(remoteBeach(place))return {"0673","06BE","0727"};
            if(place==Location::Plaza)return {"05E8","0638","0727"};
            if(place==Location::Pond)return {"03EB","042F","0727"};
            return {"0350","0399","0727"};
        }
        if(menu==Introduction)return {"0B4D","0BA4","0BE2","0C2F"};
        std::vector<std::string> ids;
        if(!(memory&Lost))ids.push_back("0E5D");
        if(!(memory&Neighbours))ids.push_back(memory&Loan?"0EBE":"0F18");
        else if(!(memory&Loan))ids.push_back("0F6C");
        if(!(memory&Rescue))ids.push_back("0FCA");
        else if(!(memory&Loan)&&!sanctuary)ids.push_back("1039");
        if(memory&Loan){
            if(picker)ids.push_back("10B0");
            else if(!key&&!(memory&Refused))ids.push_back("110F");
        }
        if(!(memory&Trousers))ids.push_back("117C");
        ids.push_back("11D1");
        return ids;
    }
    std::vector<std::u32string> options()const{
        std::vector<std::u32string> labels;
        for(const auto& id:topics())labels.push_back(lines.at("herman"+id).front());
        return labels;
    }
    void choose(int index,Dialogue& d){
        auto ids=topics();
        if(!d.empty()||index<0||index>=int(ids.size()))return;
        const auto& id=ids[index];
        say(d,id,0);
        if(menu==View){
            if(!encounters){
                encounters=1;
                if(id=="04EF"||id=="052F"||id=="0350"||id=="03EB"||id=="05E8"||id=="0673"){say(d,"07AB");say(d,"07EF");}
                else say(d,"0806");
                leave(true);
                return;
            }
            if(id=="0727"){leave(encounters!=2&&!picker);return;}
            if(id=="04EF"||id=="052F")say(d,"08F6");
            if(id=="0486"||id=="0592")say(d,"0A10");
            if(id=="05E8")say(d,"0898");
            if(id=="0673"){say(d,"0935");say(d,"0977");}
            if(id=="0638"||id=="06BE"){say(d,"0A36");say(d,"0A48");}
            if(id=="03EB")say(d,"0845");
            if(id=="042F")say(d,"09DC");
            if(id=="0399"){say(d,"099E");say(d,"09B5");}
            if(encounters==2){menu=Common;return;}
            encounters=2;
            say(d,"0A9A",0);say(d,"0ABD");say(d,"0AED");
            menu=Introduction;
            return;
        }
        if(menu==Introduction){
            if(id=="0C2F"){leave(!picker);return;}
            if(id=="0B4D")say(d,"0C90");
            if(id=="0BA4")say(d,"0CB7");
            if(id=="0BE2"){say(d,"0CC9");say(d,"0D0B",0);}
            say(d,"0D41");
            if(place!=Location::Fort){say(d,"0D82");say(d,"0DA6");}
            say(d,"0DC7",0);say(d,"0DDD");say(d,"0E12");
            if(picker)menu=Common;
            else leave(true);
            return;
        }
        if(id=="0E5D"){
            say(d,"1302");say(d,"13E5");say(d,"1487",0);say(d,"14B9");say(d,"14E2");
            memory|=Lost;
        }else if(id=="0EBE"||id=="0F18"){
            say(d,"150B");say(d,"1598");
            memory|=Neighbours;
            if(memory&Loan)say(d,"1BE7");
        }else if(id=="0FCA"){
            memory|=Rescue; // SC 92 también activa el bit 512 al contar el rescate.
            say(d,"161F");say(d,"16D8",0);say(d,"175F");say(d,"1799");say(d,"17ED",0);
            if(sanctuary){say(d,"19C1",0);say(d,"1A24");}
            else{
                say(d,"1826",0);say(d,"185B");say(d,"187A");say(d,"18CC",0);
                say(d,"1906");say(d,"1946");say(d,"1999");
            }
            if(memory&Loan)say(d,"1BE7");
        }else if(id=="0F6C"||id=="1039"){
            memory|=Loan;
            say(d,"1A4F");say(d,"1A8D");say(d,memory&Rescue?"1ADD":"1B01");say(d,"1B38");
        }else if(id=="10B0"){
            // SC 93 [321] vuelve al menú de SC 92 tras intercambiar los objetos.
            for(int i=0;i<5;++i)VillageVisit::say(d,"villageExchange",i<3?7:0,i);
            picker=false;key=true;
        }else if(id=="110F"){
            say(d,"1C60");memory|=Refused;
        }else if(id=="117C"){
            say(d,"1C3F");memory|=Trousers;
        }else if(id=="11D1"){
            say(d,"1294");say(d,"12A9");leave(false);
        }
    }
};
}
