"""Model dondurulduktan sonra seçilen tohumla bağımsız iç kontrol.

Her dağılımda yeni ağ kurulur. 2.000 olay birer kez öğretilir. Uyku
ve tek ipuçlu sorgulama ayrı süreçlerde yapılır. Değerlendirici diğer dört
kanaldaki 112 sayıyı karşılaştırır. Bu bir dış doğrulama değildir.
"""
import hashlib
import json
import math
import os
from pathlib import Path
import random
import runpy
import subprocess
import sys
import tempfile

THREADS = {key: "1" for key in (
    "OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS",
    "BLIS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS",
)}
os.environ.update(THREADS)
sys.dont_write_bytecode = True
import numpy as np

ROOT = Path(__file__).resolve().parent
MODEL = ROOT / "model.py"
FROZEN = "4feb81582f20d833afe4190dc35f3da2f043de5303dd1f0faaf1ea194559b1f1"
SEED = 3576927492479982291
N = 2000


def sha(data):
    return hashlib.sha256(data).hexdigest()


def stream(label):
    return random.Random(f"{SEED}/{label}")


def generate(kind):
    """Python standart kitaplığıyla her kanal için ayrı çekiliş."""
    r = stream(kind)
    rows = []
    for _ in range(5 * N):
        if kind == "gaussian":
            v = [r.normalvariate(0, 1) for _ in range(28)]
            scale = 120 / math.hypot(*v)
            rows.append([round(scale * t) for t in v])
        elif kind == "uniform":
            rows.append([r.randint(-39, 39) for _ in range(28)])
        else:
            raise ValueError(kind)
    if len(set(map(tuple, rows))) != len(rows):
        raise ValueError("Yinelenen ipucu")
    return np.array(rows, dtype=np.int8).reshape(N, 5, 28)


SLEEP = """
import runpy
net = runpy.run_path("model.py")["Net"].load("bag8.bin")
print(net.sleep())
net.save("bag8.bin")
"""


def fit(world, folder):
    net_class = runpy.run_path(str(folder / "model.py"))["Net"]
    state = folder / "bag8.bin"
    net_class().save(state)
    for start in range(0, N, 20):
        net = net_class.load(state)
        for event in world[start:start + 20]:
            net.learn(event.copy())
        net.save(state)
        del net
    wake = sha(state.read_bytes())
    # Uyku sürecine olay dizisi veya sorgu sırası gönderilmez.
    sleep = subprocess.run([sys.executable, "-I", "-B", "-c", SLEEP],
                           cwd=folder, env=THREADS, stdin=subprocess.DEVNULL,
                           stdout=subprocess.PIPE, check=True)
    return {"wake_sha256": wake, "pruned": int(sleep.stdout)}


def snapshot(folder):
    return {p.name: sha(p.read_bytes()) for p in folder.iterdir()}


def predict(world, folder, schedule):
    # Yalnız model ve kalıcı ağ. Her yanıt okunmadan sonraki sorgu gönderilmez.
    initial = snapshot(folder)
    if set(initial) != {"model.py", "bag8.bin"} or initial["model.py"] != FROZEN:
        raise RuntimeError("Yalıtılmış dizin denetimi başarısız")
    inputs, outputs = hashlib.sha256(), hashlib.sha256()
    predicted, accepted = [], []
    command = [sys.executable, "-I", "-B", "-u", "model.py"]
    with subprocess.Popen(command, cwd=folder, env=THREADS,
                          stdin=subprocess.PIPE, stdout=subprocess.PIPE) as proc:
        for i, channel in schedule:
            question = {"kanal": channel, "ipucu": world[i, channel].tolist()}
            line = (json.dumps(question, separators=(",", ":")) + "\n").encode()
            inputs.update(line)
            proc.stdin.write(line)
            proc.stdin.flush()
            reply = proc.stdout.readline()
            outputs.update(reply)
            ans = json.loads(reply)
            if set(ans) != {"tahmin", "kabul"} or type(ans["kabul"]) is not bool:
                raise ValueError("Beklenmedik yanıt")
            y = np.asarray(ans["tahmin"])
            if y.shape != (5, 28) or y.dtype.kind not in "iu" or y.min() < -128 or y.max() > 127:
                raise ValueError("Beklenmedik tahmin")
            predicted.append(y.astype(np.int8))
            accepted.append(ans["kabul"])
        proc.stdin.close()
        if proc.stdout.read() or proc.wait() != 0:
            raise RuntimeError("Alt süreç denetimi başarısız")
    if snapshot(folder) != initial:
        raise RuntimeError("Sorgulama sırasında dosyalar değişti")
    return np.stack(predicted), np.array(accepted), {
        "files_unchanged": True,
        "state_bytes": (folder / "bag8.bin").stat().st_size,
        "state_sha256": initial["bag8.bin"],
        "request_jsonl_sha256": inputs.hexdigest(),
        "response_jsonl_sha256": outputs.hexdigest(),
    }


def trial(kind, source):
    world = generate(kind)
    world.flags.writeable = False
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        (folder / "model.py").write_bytes(source)
        order = list(range(N))
        channels = list(range(5)) * (N // 5)
        stream(kind + "/order").shuffle(order)
        stream(kind + "/channels").shuffle(channels)
        training = fit(world, folder)
        pred, ok, evidence = predict(world, folder, list(zip(order, channels)))
    # Hedefler hiçbir zaman sorgu sürecine verilmez.
    visible = np.array(channels)
    hidden = np.arange(5)[None, :] != visible[:, None]
    equal = (pred == world[order])[hidden].reshape(N, 112)
    exact = equal.all(axis=1)

    def stats(select):
        return {
            "queries": int(select.sum()),
            "exact_112": int((select & exact).sum()),
            "accepted": int((select & ok).sum()),
            "correct_accepted": int((select & ok & exact).sum()),
            "false_accepted": int((select & ok & ~exact).sum()),
            "rejected": int((select & ~ok).sum()),
            "correct_rejected": int((select & ~ok & exact).sum()),
        }
    return {
        **stats(np.ones(N, dtype=bool)),
        "hidden_values_correct": int(equal.sum()),
        "hidden_values_total": int(equal.size),
        "by_channel": {str(c): stats(visible == c) for c in range(5)},
        "exceptions": [
            {"query_zero_based": int(j), "event_zero_based": order[j],
             "channel": channels[j], "correct_of_112": int(equal[j].sum()),
             "accepted": bool(ok[j])}
            for j in np.flatnonzero(~exact | ~ok)
        ],
        "data_sha256": sha(world.tobytes()),
        **training, **evidence,
    }


def main():
    source = MODEL.read_bytes()
    manifest = (ROOT / "SABIT.sha256").read_text(encoding="utf-8").splitlines()
    if sha(source) != FROZEN or f"{FROZEN}  model.py" not in manifest:
        raise RuntimeError("Model dondurulan sürümle eşleşmiyor")
    result = {
        "scope": "Bağımsız iç kontrol. Dış kör doğrulama değildir.",
        "seed": str(SEED), "model_sha256": FROZEN, "python": sys.version.split()[0],
        "numpy": np.__version__, "blas_threads": 1,
        "protocol": "Her dünya için yeni Net(), 100 × 20 tekil öğrenme, tur sonunda kayıt, ayrı süreçte bir uyku. Her olay için tek sorgu. Her kanal 400 kez seçilir. Sorgu sürecine yalnız kanal ve ipucu gönderilir.",
        "criterion": "Kabul kararından bağımsız olarak 112 gizli int8 değerinin tümü aynıysa exact_112. Kabul edilen ancak bu ölçütü sağlamayan tahmin false_accepted.",
        "gaussian": trial("gaussian", source),
        "uniform": trial("uniform", source),
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
