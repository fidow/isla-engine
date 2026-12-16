#pragma once
#include "engine/navigation/path.hpp"

namespace isla {
// For overview maps where an actor can move one pixel in either axis per tick.
// The mask is built once. Breadth-first search minimizes elapsed ticks.
class MapGrid {
    int width,height;
    std::vector<Byte> open;
    int index(Point p)const{return p.y*width+p.x;}
    Point point(int i)const{return {i%width,i/width};}
    bool valid(Point p)const{
        return p.x>=0&&p.x<width&&p.y>=0&&p.y<height&&open[index(p)];
    }
public:
    MapGrid(const WalkMap& map,int w,int h):width(w),height(h),open(w*h){
        for(int i=0;i<w*h;++i)open[i]=nearest(map,point(i)).distance==0;
    }
    std::deque<Point> path(Point from,Point to)const{
        std::deque<Point> result;
        if(!valid(from)||!valid(to)||from==to)return result;
        int start=index(from),end=index(to);
        std::vector<int> parent(open.size(),-1);
        std::vector<int> queue{start};
        parent[start]=start;
        for(size_t head=0;head<queue.size()&&parent[end]<0;++head){
            int at=queue[head];
            Point p=point(at);
            int dx=p.x<to.x?1:-1,dy=p.y<to.y?1:-1;
            Point next[]={{dx,0},{0,dy},{dx,dy},{dx,-dy},{-dx,dy},{-dx,0},{0,-dy},{-dx,-dy}};
            for(auto delta:next){
                Point q{p.x+delta.x,p.y+delta.y};
                if(!valid(q)||parent[index(q)]!=-1)continue;
                if(delta.x&&delta.y&&!valid({p.x,q.y})&&!valid({q.x,p.y}))continue;
                parent[index(q)]=at;
                queue.push_back(index(q));
            }
        }
        if(parent[end]>=0)for(int i=end;i!=start;i=parent[i])result.push_front(point(i));
        return result;
    }
};
}
