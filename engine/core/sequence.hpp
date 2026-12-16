#pragma once
#include <coroutine>
#include <exception>
namespace isla {
// El guion cede el control mientras el motor actualiza el resto del mundo.
class Sequence {
public:
    struct promise_type {
        Sequence get_return_object(){return Sequence{std::coroutine_handle<promise_type>::from_promise(*this)};}
        std::suspend_always initial_suspend() noexcept {return {};}
        std::suspend_always final_suspend() noexcept {return {};}
        std::suspend_always yield_value(int ticks) noexcept {remaining=ticks;return {};}
        void return_void() {}
        void unhandled_exception(){std::terminate();}
        int remaining=0;
    };
    using Handle=std::coroutine_handle<promise_type>;
    explicit Sequence(Handle h):handle(h){}
    Sequence(const Sequence&)=delete;
    ~Sequence(){handle.destroy();}
    bool done()const{return handle.done();}
    void advance(){
        if(!done()&&--handle.promise().remaining<=0)handle.resume();
    }
private:
    Handle handle;
};
}
