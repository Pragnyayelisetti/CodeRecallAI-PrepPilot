"""One short-lived QuickJS context. No Python functions or OS bindings exposed."""

import json, sys
import quickjs


def main():
    req = json.load(sys.stdin)
    context = quickjs.Context()
    context.set_time_limit(1)
    context.set_memory_limit(32 * 1024 * 1024)
    context.set_max_stack_size(512 * 1024)
    context.set("input", req["stdin"])
    context.eval("""
        const lines=input.trimEnd().split(/\\r?\\n/);
        let position=0, output="";
        const readline=()=>lines[position++];
        const print=(...args)=>{output=(output+args.join(" ")+"\\n").slice(0,8192)};
        const console={log:print};
        const frames=[];
        const trace=(v)=>{ if(frames.length<40)frames.push(String(v).slice(0,120)) };
    """)
    try:
        context.eval(req["code"])
        result = context.eval(
            "JSON.stringify({stdout:output,frames:frames}).slice(0,60000)"
        )
        print(result)
    except quickjs.JSException as exc:
        print(json.dumps({"error": str(exc)[:1000]}))


if __name__ == "__main__":
    main()
