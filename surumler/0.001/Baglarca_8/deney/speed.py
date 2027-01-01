"""Linux, tek mantıksal CPU. Örnek: python speed.py somefolder/bag8.bin 765301"""
import json
import os
from pathlib import Path
import subprocess
import sys
from time import perf_counter_ns


def pin_cpu():
    sys.dont_write_bytecode = True
    for name in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS",
                 "BLIS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS"):
        os.environ[name] = "1"
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0, {cpu})
    return cpu


def memory():
    status = {}
    for line in Path("/proc/self/status").read_text().splitlines():
        key, _, value = line.partition(":")
        if key in ("VmRSS", "VmHWM", "Threads"):
            status[key] = int(value.split()[0])
    if status["Threads"] != 1 or len(os.sched_getaffinity(0)) != 1:
        raise RuntimeError("Tek iş parçacığı ve tek CPU gerekli")
    return dict(rss_kib=status["VmRSS"], peak_rss_kib=status["VmHWM"],
                threads=status["Threads"])


def stats(ns):
    import numpy as np
    median, p95 = np.percentile(ns, [50, 95], method="linear")
    return dict(n=len(ns), median_us=round(float(median) / 1000, 4),
                p95_us=round(float(p95) / 1000, 5), sum_ms=sum(ns) / 1e6)


def array_bytes(namespace):
    """Modelin kalıcı NumPy dizileri ve demetlerdeki diziler."""
    import numpy as np
    result = {}
    for name, value in namespace.items():
        if isinstance(value, np.ndarray):
            result[name] = value.nbytes
        elif isinstance(value, tuple):
            for i, a in enumerate(value):
                if isinstance(a, np.ndarray):
                    result[f"{name}[{i}]"] = a.nbytes
    return result


def recall_worker(path):
    import numpy as np
    import model
    from model import Net

    # Bu sürece yalnız kanal numaraları ve 28 baytlık ipuçları gelir.
    rows = np.frombuffer(sys.stdin.buffer.read(), "i1").reshape(1001, 29)
    c, cue = int(rows[0, 0]), rows[0, None, 1:]
    mem = {"before_load": memory()}
    start = perf_counter_ns()
    net = Net.load(path)
    loaded = perf_counter_ns()
    net.recall(c, cue)
    first = perf_counter_ns()
    mem["after_first"] = memory()
    ns = []
    accepted = 0
    for row in rows[1:]:
        c, cue = int(row[0]), row[None, 1:]
        start_call = perf_counter_ns()
        _, ok = net.recall(c, cue)
        ns.append(perf_counter_ns() - start_call)
        accepted += int(ok[0])
    mem["after_recall"] = memory()
    arrays = array_bytes(vars(net))
    weights = {k: v for k, v in arrays.items() if not k.startswith("_cache")}
    cache = {k: v for k, v in arrays.items() if k.startswith("_cache")}
    fixed = array_bytes(vars(model))
    sizes = dict(weights=weights, cache=cache, module=fixed,
                 weights_total=sum(weights.values()), cache_total=sum(cache.values()),
                 module_total=sum(fixed.values()), warm_total=sum(arrays.values()) + sum(fixed.values()))
    return dict(load_ms=(loaded - start) / 1e6, first_recall_ms=(first - loaded) / 1e6,
                first_ready_ns=first, recall=dict(**stats(ns), accepted=accepted),
                nbytes=sizes, recall_memory=mem)


def learn_worker():
    import numpy as np
    from model import Net

    rows = np.frombuffer(sys.stdin.buffer.read(), "i1").reshape(2000, 5, 28)
    net = Net()
    mem = {"before_learn": memory()}
    ns = []
    for event in rows:
        start = perf_counter_ns()
        net.learn(event)
        ns.append(perf_counter_ns() - start)
    mem["after_learn"] = memory()
    start = perf_counter_ns()
    net.sleep()
    sleep_ns = perf_counter_ns() - start
    mem["after_sleep"] = memory()
    return dict(learn=stats(ns), sleep_ms=sleep_ns / 1e6, learn_memory=mem)


def measure(path, seed, cpu):
    import numpy as np
    from data import channels, events

    x = events(seed)
    ch = channels()
    # İlk yanıt ikinci bloktan. Sonraki 1.000 çağrı BG7 ana blok sırasındadır.
    ix = np.r_[1000, 0:1000]
    queries = np.column_stack((ch[ix].astype("i1"), x[ix, ch[ix]])).tobytes()
    cmd = [sys.executable, "-BsE", str(Path(__file__).resolve())]
    start = perf_counter_ns()
    recall = json.loads(subprocess.check_output(cmd + ["--recall", path], input=queries))
    startup_ms = (recall.pop("first_ready_ns") - start) / 1e6
    learn = json.loads(subprocess.check_output(cmd + ["--learn"], input=x.tobytes()))
    peak = max(recall["recall_memory"]["after_recall"]["peak_rss_kib"],
               learn["learn_memory"]["after_sleep"]["peak_rss_kib"])
    cpu_name = next((line.split(":", 1)[1].strip()
                     for line in Path("/proc/cpuinfo").read_text().splitlines()
                     if line.startswith("model name")), None)
    return dict(seed=seed, file_bytes=path.stat().st_size, cpu=cpu_name, logical_cpu=cpu,
                python=sys.version.split()[0], numpy=np.__version__,
                startup_to_first_ms=startup_ms, peak_rss_kib=peak, **recall, **learn,
                method=[
                    "Süreler perf_counter_ns, yüzdelikler doğrusal. Dosya önbelleği boşaltılmadı.",
                    "startup_to_first_ms yeni süreç başlatılmasından ilk yanıtın bellekte oluşmasına kadar. Python, NumPy, ipuçlarının aktarımı ve yükleme dahil.",
                    "load_ms yalnız Net.load, first_recall_ms yalnız ilk tekli çağrı (olay 1001). Ardından ilk 1000 olay sırayla, kanal başına 200 tekli çağrı.",
                    "Ayrı süreçte boş Net üzerinde 2000 tekli öğrenme ve ardından bir uyku. Girdi hazırlama çağrı sürelerine dahil değil.",
                    "Tepe RSS iki ölçüm sürecinin en yüksek VmHWM değeri (KiB). Python, NumPy ve girdi tamponları dahil. nbytes dizilerin veri baytları."
                ])


if __name__ == "__main__":
    cpu = pin_cpu()
    if sys.argv[1:] == ["--learn"]:
        report = learn_worker()
    elif len(sys.argv) == 3 and sys.argv[1] == "--recall":
        report = recall_worker(Path(sys.argv[2]))
    elif len(sys.argv) == 3:
        report = measure(Path(sys.argv[1]), int(sys.argv[2]), cpu)
    else:
        raise SystemExit("python speed.py somefolder/bag8.bin 765301")
    print(json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False))
