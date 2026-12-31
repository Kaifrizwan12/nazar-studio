"""proofs_runs.py: what a batch run of Blender gives back. Plain Python, starts one Blender after the other.
  python proofs_runs.py <blender program> <out folder> [name ...]        writes proofs_runs.json"""
import json, os, re, shutil, subprocess, sys, time, traceback

def run(*a, timeout=170):
    p = subprocess.run([BLENDER, *a], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=timeout); return p.returncode, p.stdout.decode("utf8", "replace")
def script(name, text): f = os.path.join(OUT, name); open(f, "w").write(text); return f
FAST = "import bpy,sys,os\ns=bpy.context.scene\ns.render.engine='CYCLES'\ns.cycles.samples=1\ns.cycles.use_denoising=False\ns.render.resolution_x=s.render.resolution_y=64\ns.render.resolution_percentage=100\n"

def exit_codes():
    """exit code of Blender after a Python error: without --python-exit-code, with it before -P, with it after -P; and after a syntax error, an error in a frame handler, a missing script, a missing blend file, and a picture that cannot be written"""
    bad = script("bad.py", "raise ValueError('x')\n"); syn = script("syn.py", "def (:\n"); han = script("han.py", FAST + "def f(*a): raise ValueError('in handler')\nbpy.app.handlers.frame_change_pre.append(f)\ns.frame_set(3)\nprint('REACHED')\n"); wr = script("wr.py", FAST + "s.render.filepath='Q:/no/such/drive/x.png'\nr=bpy.ops.render.render(write_still=True)\nprint('REACHED',r)\n"); ok = script("ok.py", "print('fine')\n"); b = ("-b", "--factory-startup"); e = ("--python-exit-code", "1"); r = {}
    for n, a in dict(no_flag=(*b, "-P", bad), flag_before=(*b, *e, "-P", bad), flag_after=(*b, "-P", bad, *e), syntax_error=(*b, *e, "-P", syn), handler_error=(*b, *e, "-P", han), missing_script=(*b, *e, "-P", os.path.join(OUT, "none.py")), missing_blend=("-b", os.path.join(OUT, "none.blend"), *e, "-P", ok), picture_not_written=(*b, *e, "-P", wr), good=(*b, *e, "-P", ok)).items(): c, t = run(*a); r[n] = dict(code=c, went_on="REACHED" in t or "fine" in t, says=[l for l in t.splitlines() if "rror" in l or "annot" in l][:2])
    r["holds"] = r["no_flag"]["code"] == 0 and r["flag_before"]["code"] == 1 and r["flag_after"]["code"] == 0 and r["good"]["code"] == 0; return r

def drivers():
    """drivers in an opened file in a background run: a simple expression, one that needs only built-in Python functions, one that uses bpy, one that calls a method, each without and with --enable-autoexec: value and log line"""
    f = os.path.join(OUT, "drv.blend"); mk = script("mk.py", f"""import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
for n,e in (('simple','frame*2+sin(0)'),('python_builtins','len([1,2,3])*frame'),('python_bpy','bpy.context.scene.frame_current*3'),('python_method','int(str(15).strip())')):
    o=bpy.data.objects.new(n,None); s.collection.objects.link(o); d=o.driver_add('location',0).driver; d.expression=e; print('SIMPLE',n,d.is_simple_expression)
bpy.ops.wm.save_as_mainfile(filepath=r'{f}')
"""); rd = script("rd.py", "import bpy\ns=bpy.context.scene\ns.frame_set(5)\nfor o in s.objects: print('VAL',o.name,o.evaluated_get(bpy.context.evaluated_depsgraph_get()).matrix_world.translation.x)\n"); r = {}
    c, t = run("-b", "--factory-startup", "--python-exit-code", "1", "-P", mk); r["is_simple"] = dict(re.findall(r"SIMPLE (\w+) (\w+)", t))
    for n, a in dict(without=(), with_autoexec=("--enable-autoexec",)).items(): c, t = run("-b", "--factory-startup", *a, f, "--python-exit-code", "1", "-P", rd); r[n] = dict(code=c, values={x: float(y) for x, y in re.findall(r"VAL (\w+) ([-\d.]+)", t)}, log=[l.strip() for l in t.splitlines() if "skipping" in l.lower() or "auto-execution" in l.lower() or "disabled" in l.lower() or "rror" in l][:4])
    r["holds"] = r["without"]["values"].get("simple") == 10 and r["without"]["values"].get("python_bpy") != 15 and r["with_autoexec"]["values"].get("python_bpy") == 15; return r

def resume():
    """a sequence restarted with Overwrite off after a stop: is an empty or a cut-off frame made again?"""
    d = os.path.join(OUT, "seq_%d" % int(time.time())); os.makedirs(d); q = script("seq.py", FAST + f"s.frame_start,s.frame_end=1,5\ns.render.filepath=r'{d}'+'/f_####'\ns.render.use_overwrite=False\nbpy.ops.render.render(animation=True)\n"); run("-b", "--factory-startup", "--python-exit-code", "1", "-P", q); size = {f: os.path.getsize(os.path.join(d, f)) for f in sorted(os.listdir(d))}; n = sorted(size)
    a = open(os.path.join(d, n[1]), "rb").read(); open(os.path.join(d, n[1]), "wb").write(a[:len(a) // 3]); open(os.path.join(d, n[2]), "wb").close(); os.replace(os.path.join(d, n[3]), os.path.join(d, "moved_away.png")); c, t = run("-b", "--factory-startup", "--python-exit-code", "1", "-P", q); now = {f: os.path.getsize(os.path.join(d, f)) for f in n if os.path.exists(os.path.join(d, f))}
    r = dict(frames=len(n), full_size=size[n[1]], cut_off_frame_after=now[n[1]], empty_frame_after=now[n[2]], missing_frame_after=now.get(n[3]), code=c); r["holds"] = now[n[1]] < size[n[1]] and now.get(n[3], 0) > 0; return r

def moved_project():
    """a project folder copied to another place: which picture is still found, the one with a // path or the one with a full path to the old place that is gone? And what do exit code and render say about a missing texture?"""
    a = os.path.join(OUT, "proj_%d" % int(time.time())); b = a + "_moved"; os.makedirs(a); mk = script("mkp.py", f"""import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
for n in ('rel','full'):
    i=bpy.data.images.new(n,8,8); i.filepath_raw=r'{a}/'+n+'.png'; i.file_format='PNG'; i.save()
bpy.ops.wm.save_as_mainfile(filepath=r'{a}/p.blend')
for n in ('rel','full'):
    j=bpy.data.images.load(r'{a}/'+n+'.png'); j.name='img_'+n; j.use_fake_user=True; j.filepath='//rel.png' if n=='rel' else r'{a}/full.png'
bpy.ops.wm.save_as_mainfile(filepath=r'{a}/p.blend',relative_remap=False)
"""); c, t = run("-b", "--factory-startup", "--python-exit-code", "1", "-P", mk); os.replace(a, b)
    rd = script("rdp.py", "import bpy,os\nfor i in bpy.data.images:\n    if i.name.startswith('img_'): p=bpy.path.abspath(i.filepath); print('IMG',i.name,os.path.exists(p),i.size[0],i.has_data)\n"); c2, t2 = run("-b", os.path.join(b, "p.blend"), "--factory-startup", "--python-exit-code", "1", "-P", rd); f = {m[0]: dict(found=m[1] == "True", width=int(m[2])) for m in re.findall(r"IMG (\w+) (\w+) (\d+)", t2)}; r = dict(made=c, code=c2, images=f, log=[l for l in t2.splitlines() if "annot" in l or "rror" in l][:2]); r["holds"] = f["img_rel"]["found"] and not f["img_full"]["found"]; return r

def script_in_file():
    """a blend file with a text block marked Register that writes a marker file: does it run when the file is opened in the background with factory settings, with -Y, and with -y?"""
    f, mark = os.path.join(OUT, "auto.blend"), os.path.join(OUT, "marker"); mk = script("mka.py", f"import bpy\nt=bpy.data.texts.new('run_me.py'); t.write(\"import time; open(r'{mark}','a').write(str(time.time())+'\\\\n')\"); t.use_module=True; t.use_fake_user=True\nbpy.ops.wm.save_as_mainfile(filepath=r'{f}')\n"); run("-b", "--factory-startup", "--python-exit-code", "1", "-P", mk); ok = script("ok2.py", "print('fine')\n"); lines = lambda: len(open(mark).readlines()) if os.path.exists(mark) else 0; r = {}
    for n, a in dict(factory=(), off=("-Y",), on=("-y",)).items(): z = lines(); c, t = run("-b", "--factory-startup", *a, f, "-P", ok); r[n] = dict(script_ran=lines() > z, code=c)
    r["holds"] = not r["factory"]["script_ran"] and not r["off"]["script_ran"] and r["on"]["script_ran"]; return r

def signal_zero():
    """Windows: a helper Python with its own hidden console asks os.kill(child, 0) of a sleeping child and of one that has ended: does the call tell them apart, does it hurt the child, and does tasklist tell them apart? And does replacing a file work while another process holds it open?"""
    if os.name != "nt": return dict(note="Windows only", holds=True)
    h = script("sig.py", """import json,os,subprocess,sys,time
def ask(pid):
    try: os.kill(pid,0); return 'no error'
    except OSError as x: return type(x).__name__
def listed(pid): return str(pid) in subprocess.run(['tasklist','/FI','PID eq %d'%pid,'/NH'],capture_output=True,text=True).stdout
r={}
for n,f in (('own group',0x200),('same group',0)):
    p=subprocess.Popen([sys.executable,'-c','import time; time.sleep(20)'],creationflags=f); time.sleep(1); a=ask(p.pid); time.sleep(1); alive=p.poll() is None; b=listed(p.pid); p.kill(); p.wait(); time.sleep(.5); r[n]=dict(live=a,still_alive=alive,ended=ask(p.pid),tasklist_live=b,tasklist_ended=listed(p.pid))
json.dump(r,open(sys.argv[1],'w'))
"""); o = os.path.join(OUT, "sig_%d.json" % int(time.time())); subprocess.run([sys.executable, h, o], creationflags=0x08000000, timeout=60); r = json.load(open(o))
    a, b = os.path.join(OUT, "held.txt"), os.path.join(OUT, "new.txt"); open(a, "w").write("old"); open(b, "w").write("new"); q = open(a)
    try: os.replace(b, a); r["replace_while_open"] = "worked"
    except OSError as x: r["replace_while_open"] = type(x).__name__
    q.close(); open(b, "w").write("new"); os.replace(b, a); r["replace_when_free"] = open(a).read(); r["holds"] = all(r[n]["live"] == r[n]["ended"] and r[n]["tasklist_live"] and not r[n]["tasklist_ended"] for n in ("own group", "same group")) and r["replace_while_open"] == "PermissionError"; return r

def peak_memory():
    """a 1600 x 1200 picture with 5 light groups, denoised: Blender's own peak at 1 and at 16 samples, and at 16 with tiles of 512 instead of 2048"""
    r = {}
    for n, (q, tile) in dict(one=(1, 2048), sixteen=(16, 2048), sixteen_small_tiles=(16, 512)).items():
        x = script("mem.py", FAST + f"import ctypes\ns.render.resolution_x,s.render.resolution_y=1600,1200\ns.cycles.samples={q}\ns.cycles.use_denoising=True\ns.cycles.tile_size={tile}\nv=s.view_layers[0]\nfor i in range(5): v.lightgroups.add(name='g%d'%i)\ns.render.image_settings.file_format='OPEN_EXR_MULTILAYER'\ns.render.filepath=r'{OUT}/mem.exr'\nbpy.ops.render.render(write_still=True)\nsys.path.insert(0,r'{os.path.dirname(os.path.abspath(__file__))}')\nimport proofs_common as c\nprint('PEAK',c.peak_mb())\n"); c, t = run("-b", "--factory-startup", "--python-exit-code", "1", "-P", x); r[n] = float(re.search(r"PEAK ([\d.]+)", t)[1])
    r["holds"] = abs(r["one"] / r["sixteen"] - 1) < .05 and r["sixteen_small_tiles"] > .8 * r["sixteen"]; return r

ALL = [exit_codes, drivers, resume, moved_project, script_in_file, signal_zero, peak_memory]
if __name__ == "__main__":
    BLENDER, OUT = sys.argv[1], os.path.abspath(sys.argv[2]).replace("\\", "/"); os.makedirs(OUT, exist_ok=True); f = os.path.join(OUT, "proofs_runs.json"); res = json.load(open(f)) if os.path.exists(f) else {}
    for q in ALL:
        if sys.argv[3:] and q.__name__ not in sys.argv[3:]: continue
        t = time.time()
        try: r = q()
        except Exception: r = dict(error=traceback.format_exc()[-900:], holds=None)
        res[q.__name__] = dict(question=" ".join(q.__doc__.split()), **r, seconds=round(time.time() - t, 1)); print("PROOF", q.__name__, json.dumps(res[q.__name__]), flush=True); json.dump(res, open(f, "w"), indent=1)
    print("DOES NOT HOLD:", [n for n, v in res.items() if not v.get("holds")] or "none")
