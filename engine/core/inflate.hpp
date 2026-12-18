#pragma once
#include <cstddef>
#include <cstdint>
#include <span>

namespace isla::deflate {
// El búfer solo se rellena hasta el byte de la petición actual. Al alinear
// nunca se descartan bytes enteros del siguiente bloque.
struct Bits {
    std::span<const unsigned char> data;
    std::size_t pos=0;
    unsigned buffer=0,available=0;
    bool ok=true;
    unsigned read(unsigned n) noexcept {
        while(available<n){
            if(pos==data.size()){ok=false;return 0;}
            buffer|=unsigned(data[pos++])<<available;
            available+=8;
        }
        unsigned value=buffer&((1u<<n)-1);
        buffer>>=n;available-=n;
        return value;
    }
    void align() noexcept {buffer=available=0;}
};

struct Tree {
    unsigned count[16]{};
    unsigned short symbols[288];
    unsigned longest=0;

    bool build(const unsigned char* lengths,unsigned size,bool complete=false) noexcept {
        for(unsigned i=0;i<size;++i){
            unsigned n=lengths[i];
            if(n>15)return false;
            if(n)++count[n];
            if(n>longest)longest=n;
        }
        unsigned free=1,next[16]{};
        for(unsigned n=1;n<=longest;++n){
            free*=2;
            if(count[n]>free)return false;
            free-=count[n];
            next[n]=next[n-1]+count[n-1];
        }
        // Los alfabetos de datos admiten un único símbolo de un bit.
        // Una tabla de distancias vacía fallará si se intenta usar.
        if(free&&(complete||longest>1))return false;
        for(unsigned i=0;i<size;++i)
            if(lengths[i])symbols[next[lengths[i]]++]=static_cast<unsigned short>(i);
        return true;
    }
    int decode(Bits& bits) const noexcept {
        // Los códigos, a diferencia de los enteros, empiezan por el bit alto.
        unsigned code=0,base=0;
        for(unsigned n=1;n<=longest;++n){
            code=2*code+bits.read(1);
            if(!bits.ok)return -1;
            if(code<count[n])return symbols[base+code];
            code-=count[n];base+=count[n];
        }
        return -1;
    }
};

inline bool tables(Bits& bits,bool dynamic,Tree& literals,Tree& distances) noexcept {
    unsigned char lengths[288+32];
    if(!dynamic){
        for(unsigned i=0;i<288;++i)lengths[i]=i<144?8:i<256?9:i<280?7:8;
        for(unsigned i=288;i<320;++i)lengths[i]=5;
        return literals.build(lengths,288)&&distances.build(lengths+288,32);
    }
    unsigned lit=257+bits.read(5);
    unsigned dist=1+bits.read(5);
    unsigned codes=4+bits.read(4);
    if(!bits.ok||lit>286)return false;
    constexpr unsigned order[]={16,17,18,0,8,7,9,6,10,5,11,4,12,3,13,2,14,1,15};
    unsigned char sizes[19]{};
    for(unsigned i=0;i<codes;++i)sizes[order[i]]=static_cast<unsigned char>(bits.read(3));
    Tree alphabet;
    if(!bits.ok||!alphabet.build(sizes,19,true))return false;
    for(unsigned i=0;i<lit+dist;){
        int token=alphabet.decode(bits);
        if(token<0)return false;
        if(token<16){lengths[i++]=static_cast<unsigned char>(token);continue;}
        if(token==16&&!i)return false;
        unsigned char value=token==16?lengths[i-1]:0;
        unsigned repeat=token==16?3+bits.read(2):token==17?3+bits.read(3):11+bits.read(7);
        if(!bits.ok||repeat>lit+dist-i)return false;
        while(repeat--)lengths[i++]=value;
    }
    return lengths[256]&&literals.build(lengths,lit)&&distances.build(lengths+lit,dist);
}

inline bool compressed(Bits& bits,bool dynamic,std::span<unsigned char> out,
                       std::size_t& pos,unsigned window) noexcept {
    Tree literals,distances;
    if(!tables(bits,dynamic,literals,distances))return false;
    constexpr unsigned lengths[]={3,4,5,6,7,8,9,10,11,13,15,17,19,23,27,
                                  31,35,43,51,59,67,83,99,115,131,163,195,227,258};
    for(;;){
        int token=literals.decode(bits);
        if(token<0||token>285)return false;
        if(token==256)return true;
        if(token<256){
            if(pos==out.size())return false;
            out[pos++]=static_cast<unsigned char>(token);
            continue;
        }
        unsigned index=unsigned(token-257);
        unsigned length=lengths[index];
        if(index>=8&&index<28)length+=bits.read(index/4-1);
        if(!bits.ok||length>out.size()-pos||(token==284&&length==258))return false;
        int d=distances.decode(bits);
        if(d<0||d>29)return false;
        unsigned extra=d<4?0:unsigned(d/2-1);
        unsigned distance=d<4?unsigned(d+1):1+((2u+(d&1))<<extra)+bits.read(extra);
        if(!bits.ok||distance>pos||distance>window)return false;
        // La coincidencia puede solaparse con los bytes recién emitidos.
        for(unsigned i=0;i<length;++i){out[pos]=out[pos-distance];++pos;}
    }
}
}

namespace isla {
inline bool inflatePixels(std::span<const unsigned char> input,std::span<unsigned char> output) noexcept {
    if(input.size()<8||(input[0]&15)!=8||input[0]>0x78||(input[1]&32)
       ||(input[0]*256+input[1])%31)return false;
    unsigned window=1u<<(8+(input[0]>>4));
    deflate::Bits bits{input.subspan(2,input.size()-6)};
    std::size_t pos=0;
    bool last;
    do{
        last=bits.read(1)!=0;
        unsigned type=bits.read(2);
        if(!bits.ok||type==3)return false;
        if(type==0){
            bits.align();
            unsigned length=bits.read(16);
            unsigned inverse=bits.read(16);
            if(!bits.ok||(length^inverse)!=65535||length>output.size()-pos
               ||length>bits.data.size()-bits.pos)return false;
            for(unsigned i=0;i<length;++i)output[pos++]=bits.data[bits.pos++];
        }else if(!deflate::compressed(bits,type==2,output,pos,window))return false;
    }while(!last);
    if(pos!=output.size()||bits.pos!=bits.data.size())return false;
    std::uint32_t a=1,b=0,check=0;
    for(auto byte:output){
        a+=byte;if(a>=65521)a-=65521;
        b+=a;if(b>=65521)b-=65521;
    }
    for(auto byte:input.last(4))check=(check<<8)|byte;
    return check==((b<<16)|a);
}
}
