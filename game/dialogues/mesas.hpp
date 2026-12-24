#pragma once
#include "game/dialogues/taberna.hpp"
namespace lookout::tavern {
inline std::vector<Line> Session::options()const{
    using enum Line;
    if(!pages.empty())return {};
    std::vector<Line> items;
    const auto& m=memory;
    switch(menu){
    case Menu::Ambition:return {threat,pirate,fireman};
    case Menu::Trials:{
        constexpr Line topics[][3]={{askSword,repeatSword,showSword},{askIdol,repeatIdol,showIdol},{askGold,repeatGold,showGold}};
        for(int i=0;i<3;++i)if(m.trials[i]!=Progress::Accepted)items.push_back(topics[i][int(m.trials[i])]);
        if(!m.insulted)items.push_back(insult);
        if(!m.heardRecipe)items.push_back(recipe);
        items.push_back(leave);break;
    }
    case Menu::Bark:return {guau,woof,ruff,snarl};
    case Menu::Translate:return {worf,aroof,wuf,yip};
    case Menu::Introduce:
        if(!m.exchangedNames)items.push_back(m.offended?yourName:myName);
        if(!m.knowsLeaders)items.push_back(arePirate);
        if(!m.knowsLeaders)items.push_back(m.knowsGovernor?speakLeaders:inCharge);
        else if(!m.knowsGovernor)items.push_back(whereGovernor);
        items.push_back(pleasure);break;
    case Menu::Authority:return {talkLeaders,locateGovernor,greatBye};
    case Menu::Name:
        if(!m.defendedName)items.push_back(likeName);
        items.insert(items.end(),{whoAreYou,stupid,offended});break;
    case Menu::Governor:return {whyNot,welcomeEverywhere,visit};
    case Menu::Rumors:return {why,pirateName,badLuck};
    case Menu::Reason:return {become,adventure,unsure,none};
    case Menu::Interview:
        if(!m.introduced)items.push_back(introduce);
        if(!m.hasStory){
            if(m.knowsGovernor)items.push_back(m.knowsRejection?
                (m.heardChuck?(m.heardDeath?whatChuck:tellStory):whoPirate):unwelcome);
            else if(m.heardChuck)items.push_back(meansChuck);
        }
        if(!m.askedTarget)items.push_back(target);
        if(items.size()<3&&!m.askedDrink)items.push_back(drinkWhere);
        if(items.size()<3&&!m.askedFace)items.push_back(face);
        items.push_back(disturb);break;
    case Menu::Death:return {afraid,worse,howDied,sinister};
    case Menu::Ghost:return {next,secret,tale};
    case Menu::Sales:
        if(!m.answered)items.push_back(yourself);
        if(!m.complimented)items.push_back(hat);
        if(!m.heardPitch)items.push_back(game);
        else if(m.calledAd)items.push_back(advert);
        items.push_back(goodbye);break;
    default:break;
    }
    return items;
}
inline void Session::drawPortrait(Screen& screen)const{
    const Room& room=guest==Guest::Mancomb?mancomb::scene:guest==Guest::Estevan?estevan::scene:vendor::scene;
    auto& tiles=guest==Guest::Mancomb?mancomb::tiles:guest==Guest::Estevan?estevan::tiles:vendor::tiles;
    auto draw=[&](int id){Town::tile(screen,room,tiles,id);};
    screen.camera=0;
    screen.palette=room.colors;screen.mask=room.mask;
    screen.background(room.background,0,guest==Guest::Vendor&&vendorMode4);
    int pose=pages.empty()?heldFace:pages.current().pose;
    if(pose)draw(pose);
    // LS 200 deja 841 activo bajo la sonrisa 837 y al retirarla.
    else if(guest==Guest::Mancomb&&mancombBlinked)draw(841);
    else if(guest==Guest::Vendor){
        if(int eyes=ad.eyes(tick))draw(eyes);
    }
    if(guest==Guest::Estevan&&estevanLayer)draw(897);
    if(int frame=vendorFrame())draw(frame);
    screen.palette=room.colors;
}
inline void Session::drawSpeech(Screen& screen,Point hero)const{
    if(pages.empty()||holding())return;
    const Page& page=pages.current();
    if(guest==Guest::Vendor&&ad.visible(tick)){
        const auto& text=script.at(Line::adLabel).front();
        screen.label(text,{160-screen.textWidth(text)/2,160},10);
    }
    const bool player=page.voice==Voice::Player;
    if(directAnswer&&player){screen.actorSpeech(page.text,hero,15);return;}
    if(directAnswer&&guest==Guest::Leaders){screen.actorSpeech(page.text,{440,132},14);return;}
    const auto at=origin(player);
    if(player){screen.fixedSpeech(page.text,at.x,at.y,15);return;}
    if(portrait()){
        int ink=guest==Guest::Vendor?9:guest==Guest::Mancomb?12:6;
        screen.fixedSpeech(page.text,at.x,at.y,ink);
    }else if(guest==Guest::Dog)screen.fixedSpeech(page.text,at.x,at.y,7);
    else if(page.pose==9){
        // LS 220 conserva las tres impresiones sucesivas con keepText.
        // Las pruebas van en tres filas. El brindis y la risa comparten fila.
        const bool trials=page.text==script.at(Line::three).front();
        if(page.initial-page.duration>=(trials?9:3)*cycle)return;
        constexpr Point speech[][3]={
            {{50,30},{89,39},{155,48}},{{20,30},{91,30},{156,30}},{{1,30},{79,30},{157,30}}
        };
        const auto& positions=speech[trials?0:page.text==script.at(Line::chorus).front()?1:2];
        constexpr int inks[]={9,14,13};
        for(int i=0;i<3;++i)
            screen.paragraph(screen.voiceFont,page.text,positions[i],320,screen.voiceHeight,inks[i],false);
    }else screen.fixedSpeech(page.text,at.x,at.y,page.pose==7?14:page.pose==8||page.pose==11?13:9);
}
}
