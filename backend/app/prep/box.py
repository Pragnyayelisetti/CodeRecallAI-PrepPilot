"""Commands for the disposable compiler container. No source is run on the app host."""

PROGRAMS = {
    "Python": ("Main.py", "", "python3 -I -B Main.py"),
    "C++": ("Main.cpp", "g++ -O2 -std=c++17 Main.cpp -o main", "./main"),
    "C": ("Main.c", "gcc -O2 -std=c11 Main.c -lm -o main", "./main"),
    "Java": ("Main.java", "javac -J-Xmx256m Main.java", "java -Xmx192m Main"),
    "Go": ("Main.go", "go build -p 1 -o main Main.go", "./main"),
    "Rust": ("Main.rs", "rustc --edition=2021 Main.rs -o main", "./main"),
    "Ruby": ("Main.rb", "", "ruby Main.rb"),
    "TypeScript": (
        "Main.ts",
        "tsc --target es2018 --module commonjs --skipLibCheck Main.ts",
        "node Main.js",
    ),
    "C#": (
        "Main.cs",
        "mcs -langversion:latest -r:System.Core -out:Main.exe Main.cs",
        "mono Main.exe",
    ),
    "Kotlin": (
        "Main.kt",
        "kotlinc -J-Xmx384m Main.kt -include-runtime -d main.jar",
        "java -Xmx192m -jar main.jar",
    ),
    "PHP": ("Main.php", "", "php -n Main.php"),
    "Swift": (
        "Main.swift",
        "swiftc -module-cache-path /tmp/modules Main.swift -o main",
        "./main",
    ),
    "Scala": (
        "Main.scala",
        "scalac -J-Xmx384m Main.scala",
        "java -Xmx192m -cp .:/usr/share/java/scala-library.jar Main",
    ),
}
if __name__ == "__main__":
    import os, sys, json, subprocess, tempfile, signal, resource

    if __file__ != "/opt/box.py" or os.getcwd() != "/work":
        raise SystemExit("Use the isolated runner image")

    def call(cmd, input_text, seconds):
        with tempfile.TemporaryFile() as out, tempfile.TemporaryFile() as err:
            proc = subprocess.Popen(
                cmd.split(),
                stdin=subprocess.PIPE,
                stdout=out,
                stderr=err,
                start_new_session=True,
                close_fds=True,
            )
            try:
                proc.communicate(input_text.encode(), timeout=seconds)
            except subprocess.TimeoutExpired:
                return {"error": "Time limit exceeded."}
            finally:
                try:
                    os.killpg(proc.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
            out.seek(0)
            err.seek(0)
            value = out.read(8193).decode(errors="replace")
            if proc.returncode:
                return {
                    "error": err.read(8192).decode(errors="replace")
                    or value
                    or "Execution stopped."
                }
            if len(value) > 8192:
                return {"error": "Output limit exceeded."}
            return {"stdout": value}

    resource.setrlimit(resource.RLIMIT_FSIZE, (48 * 1024 * 1024, 48 * 1024 * 1024))
    data = json.load(sys.stdin)
    filename, compile_cmd, run = PROGRAMS[data["language"]]
    with open(filename, "w", encoding="utf-8") as f:
        f.write(data["source"])
    built = call(compile_cmd, "", 55) if compile_cmd else {}
    outputs = []
    for stdin in data["inputs"]:
        result = built if "error" in built else call(run, stdin, 5)
        outputs.append(result)
        if "error" in result:
            break
    print(json.dumps(outputs))
