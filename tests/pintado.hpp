#pragma once
#ifdef _WIN32
#include <fcntl.h>
#include <io.h>
#endif

// Para research/pintado_salas.py. Las posiciones señalan bloques del paquete
// compilado. Mantener el índice en el byte bajo distingue tintas RGB idénticas.
static int tracePlanes(){
#ifdef _WIN32
    CHECK(_setmode(_fileno(stdout),_O_BINARY)!=-1);
#endif
    std::array<Color,256> indices{};
    for(int i=0;i<256;++i)indices[i]=0xff000000u|i;
    int width,height,camera,depth,count;
    while(std::cin>>width>>height>>camera>>depth>>count){
        CHECK(width>=320&&width<=4096&&height>0&&height<=200&&camera>=0&&camera<=width-320);
        CHECK(depth>=0&&depth<=2&&count>=0&&count<=100);
        auto layer=[](int w,int h){
            size_t offset;
            CHECK(std::cin>>offset);
            const auto& pixels=isla::art::store.pixels;
            CHECK(offset<sizeof(pixels)&&size_t(w)*h<=sizeof(pixels)-offset);
            return Bitmap{w,h,pixels+offset};
        };
        auto image=[&](int w,int h,std::array<Bitmap,2>& masks){
            auto picture=layer(w,h);
            for(int i=0;i<depth;++i){
                masks[i]=layer(w,h);
                if(i)masks[i-1].nextPlane=&masks[i];
            }
            if(depth)picture.localMask=masks.data();
            return picture;
        };
        std::array<Bitmap,2> masks{};
        const auto room=image(width,height,masks);
        Screen screen(indices.data(),masks[0],font);
        screen.camera=camera;
        screen.background(room,0);
        for(int item=0;item<count;++item){
            int x,y,w,h;
            CHECK(std::cin>>x>>y>>w>>h);
            CHECK(w>0&&w<=4096&&h>0&&h<=256&&x>=0&&x<4096&&y>=0&&y<256);
            std::array<Bitmap,2> planes{};
            screen.tile(image(w,h,planes),{x,y},0);
        }
        std::vector<Byte> page;
        page.reserve(320*height+40*height*depth);
        for(int i=0;i<320*height;++i)page.push_back(Byte(screen.pixels[i]));
        for(int i=1;i<=depth;++i){
            auto mask=screen.plane(i);
            CHECK(mask);
            for(int y=0;y<height;++y)for(int x=0;x<320;x+=8){
                Byte bits=0;
                for(int bit=0;bit<8;++bit)if(mask[y*width+camera+x+bit])bits|=128>>bit;
                page.push_back(bits);
            }
        }
        std::cout.write(reinterpret_cast<const char*>(page.data()),page.size());
        std::cout.flush();
        CHECK(std::cout.good());
    }
    return std::cin.eof()?0:1;
}
