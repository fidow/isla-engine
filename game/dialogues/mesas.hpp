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
    if(portrait()){
        bool left=guest==Guest::Mancomb;
        if(page.voice==Voice::Player)screen.speech(page.text,left?240:80,8,15);
        else if(guest==Guest::Vendor)screen.speech(page.text,184,34,9);
        else screen.speech(page.text,left?80:240,8,left?12:6);
    }else if(page.voice==Voice::Player)screen.actorSpeech(page.text,hero,15);
    else if(guest==Guest::Dog)screen.fixedSpeech(page.text,dogPan?210:280,60,7);
    else if(page.pose==9){
        constexpr int inks[]={9,14,13};
        for(int i=0;i<3;++i)screen.speech(page.text,80+i*60,34+i*12,inks[i]);
    }else screen.speech(page.text,140,40,page.pose==7?14:page.pose==8||page.pose==11?13:9);
}
}
