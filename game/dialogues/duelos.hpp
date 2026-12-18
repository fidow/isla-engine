#pragma once
#include "recursos.hpp"
#include "engine/core/random.hpp"
#include <bitset>
#include <istream>
#include <ostream>

namespace lookout::duel {
// Cada réplica corresponde a un insulto común y uno de la maestra.
// SC 87 deja a cero las tres casillas del ataque 33. Se aprende, pero no se puede contrarrestar.
struct Knowledge {
    std::bitset<16> attacks,replies;
    std::bitset<17> masterAttacks;
    void study(Topic topic){
        attacks.set(int(topic));replies.set(int(topic));
    }
    void lesson(){
        study(Topic::plumero);
        study(Topic::granjero);
    }
};
struct Record {
    Knowledge known;
    int victories=0,defeats=0;
    bool lostByScore=false; // Bit 506 no cambia al rendirse en un menú.
    // Var 279 permanece entre combates. Al llegar a uno se omiten los asaltos extra.
    int practice=3;
    isla::ScriptRandom scriptRandom;
    bool eligible()const{return victories>=3;}
    void write(std::ostream& out)const{
        out<<' '<<known.attacks.to_ulong()<<' '<<known.replies.to_ulong()
           <<' '<<known.masterAttacks.to_ulong()<<' '<<victories<<' '<<defeats;
        if(defeats&&!lostByScore)out<<'~';
        bool started=scriptRandom!=isla::ScriptRandom{};
        if(practice!=3||started)out<<':'<<practice;
        if(started)out<<':'<<scriptRandom.first<<':'<<scriptRandom.second;
    }
    bool read(std::istream& in){
        int attacks,replies,master;
        if(!(in>>attacks>>replies>>master>>victories>>defeats)
           ||attacks<0||attacks>65535||replies<0||replies>65535||master<0||master>131071
           ||victories<0||defeats<0)return false;
        // Los guardados anteriores usaban el total de derrotas para el primer cierre.
        lostByScore=defeats>0;
        if(!in.eof()&&in.peek()=='~'){
            if(!defeats)return false;
            in.get();lostByScore=false;
        }
        practice=3;scriptRandom={};
        if(!in.eof()&&in.peek()==':'){
            in.get();
            if(!(in>>practice)||practice<1||practice>3)return false;
            if(!in.eof()&&in.peek()==':'){
                in.get();
                long long a,b;
                if(!(in>>a)||in.get()!=':'||!(in>>b)||a<=0||b<=0||a>4294967295LL||b>4294967295LL)return false;
                // El bit más alto se descarta al avanzar. Por sí solo deja el registro a cero.
                if(a==0x80000000LL||b==0x80000000LL)return false;
                scriptRandom={std::uint32_t(a),std::uint32_t(b)};
            }else if(practice==3)return false;
        }
        known.attacks=attacks;known.replies=replies;known.masterAttacks=master;
        return true;
    }
    bool valid(bool trained,bool usedBeforeTraining=false)const{
        if(!trained)return (usedBeforeTraining||scriptRandom==isla::ScriptRandom{})&&practice==3&&!victories&&!defeats&&known.attacks.none()
            &&known.replies.none()&&known.masterAttacks.none();
        Knowledge school;
        school.lesson();
        return (known.replies&school.replies)==school.replies
            &&(known.replies&~known.attacks).none()&&(eligible()||known.masterAttacks.none());
    }
};

// Índices de frase base cero. Las dos series de ataques comparten réplica.
struct Contest {
    bool master;
    int player=0,rival=0;
    bool playerStarts=false;
    std::bitset<17> heard;
    std::bitset<33> unavailable;
    int pending=-1;
    bool yielded=false,recorded=false;
    int target()const{return master?5:3;}
    bool finished()const{return yielded||player>=target()||rival>=target();}
    bool commit(Record& record){
        if(!finished()||recorded)return false;
        auto& total=player>=target()?record.victories:record.defeats;
        if(total<2147483647)++total;
        recorded=true;
        return true;
    }
    void score(bool won){
        if(won)++player;
        else ++rival;
        pending=-1;
        playerStarts=won&&!master;
    }
    // SC_0080 vuelve a sortear hasta veinte veces antes de admitir repetición.
    template<class Random>
    bool prompt(Knowledge& known,Random&& random){
        if(finished()||playerStarts||pending!=-1)return false;
        int index=0;
        for(int i=0;i<20;++i){
            index=random(master?17:16);
            if(!heard.test(index))break;
        }
        pending=index;
        heard.set(index);
        if(master){
            if(!known.masterAttacks.test(index))unavailable.set(index+16);
            known.masterAttacks.set(index);
        }else{
            if(!known.attacks.test(index))unavailable.set(index);
            known.attacks.set(index);
        }
        return true;
    }
    // SC_0157 y SC_0158. Los valores finales son frases genéricas y rendición.
    std::vector<int> choices(const Knowledge& known)const{
        std::vector<int> result;
        if(finished()||(!playerStarts&&pending<0))return result;
        if(playerStarts){
            for(int i=0;i<33;++i){
                bool learned=i<16?known.attacks.test(i):known.masterAttacks.test(i-16);
                if(learned&&!unavailable.test(i))result.push_back(i);
            }
            for(int i=33;i<=36;++i)result.push_back(i);
        }else{
            for(int i=0;i<16;++i)if(known.replies.test(i))result.push_back(i);
            for(int i=16;i<=20;++i)result.push_back(i);
        }
        return result;
    }
    const std::u32string& attack(int index)const{
        if(index<16)return pairs.at(index).pirate;
        if(index<32)return pairs.at(index-16).master;
        if(index==32)return unanswerableMaster;
        if(index==36)return yieldAttack;
        return defaultAttacks.at(index-33);
    }
    const std::u32string& reply(int index)const{
        if(index<16)return pairs.at(index).reply;
        if(index==20)return yieldReply;
        return defaultReplies.at(index-16);
    }
    bool respond(const Knowledge& known,int answer){
        if(finished()||playerStarts||pending<0||answer<0||answer>20
           ||(answer<16&&!known.replies.test(answer)))return false;
        if(answer==20)yielded=true;
        else if(answer!=19)score(pending<16&&pending==answer);
        return true;
    }
    bool challenge(Knowledge& known,int index,int opponent,int roll){
        if(finished()||!playerStarts||master||opponent<2||opponent>7||roll<0||roll>10)return false;
        auto allowed=choices(known);
        if(std::find(allowed.begin(),allowed.end(),index)==allowed.end())return false;
        if(index==36){yielded=true;return true;}
        if(index<33)unavailable.set(index);
        // SC 79 devuelve -1 ante una frase de Carla. SC 81 salta a 0035 y da el punto al jugador.
        bool countered=index>=33||(index<16&&roll<skill.at(opponent-2));
        if(countered&&index<16)known.replies.set(index);
        score(!countered);
        return true;
    }
};
}
