"""Ham çıktıdan yayın tablolarını türetir. Girdilerin ve deponun üzerine yazmaz."""
import csv
import io
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def tables(out):
    def read(path):
        return json.loads((out / (path+".json")).read_text(encoding="utf-8"))

    def pretty(d):
        return json.dumps(d, indent=2, ensure_ascii=False) + "\n"

    stream = io.StringIO()
    writer = csv.writer(stream, lineterminator="\n")
    fields = "n exact accepted_exact false_accept rejected accepted_full140 all5_accepted one_accepted_exact one_raw one_false_accept first_half last_half mixed".split()
    writer.writerow(["run", "condition", "events", *fields, "ses", "goruntu", "metin", "mekan", "duygu"])
    for run in ("main_765301", "tekrar_136102", "tekrar_802217", "common_648153"):
        for condition, r in read(run + "/scores").items():
            if r["accepted_exact"] + r["false_accept"] + r["rejected"] != r["n"]:
                raise ValueError((run, condition))
            writer.writerow([run, condition, r["n"]//5, *(r[k] for k in fields), *r["by_channel"]])

    continuous = read("continuous")
    for arm in ("wake", "local_sleep"):
        continuous[arm] = {k:v for k,v in continuous[arm].items() if not k.endswith("_s")}
    age = read("age_test")
    age.pop("size")  # Deney kodunun eski boyutu, dağıtım paketi ayrı hesaplanır.
    sleep = dict(arms=read("main_765301/sleep"), training=read("main_765301/train"),
                 immediate=read("immediate"), continuous=continuous, usage=age,
                 research_repeated=[{k:r[k] for k in ("sleep_calls","accepted_exact","false_accept","rejected")}
                                    for r in read("repeated")["stages"]],
                 distribution_repeated=read("stabilize"))

    shared = {}
    for seed in (765301,136102,802217):
        name = f"shared_{seed}"
        shared[name] = read(name+"/shared")
        shared[name]["many"].pop("per_sound")
    overload = read("overload")
    for stage in overload["stages"]:
        stage["total"] = {k:sum(stage[g][k] for g in ("first_1000","second_1000","added"))
                          for k in ("n","accepted_exact","false_accept","rejected")}
    limits = dict(overload=overload, inverse=read("inverse_check"), shared=shared,
                  ambiguity=read("ambiguity"), twins=read("twins_765301/twins"),
                  width=read("extra_width"))

    audit = read("logcheck")
    blind = read("blind")
    check = {k:blind[k] for k in ("seed", "scope", "model_sha256")}
    for name in ("gaussian","uniform"):
        check[name] = {k:v for k,v in blind[name].items() if k not in ("exceptions","by_channel")}
    weights = read("weights")
    parts = dict(state=weights["saved_bytes"], core=(ROOT/"model.py").stat().st_size,
                 usage=(ROOT/"usage.py").stat().st_size, counters=weights["active_cells"])
    total = sum(parts.values())
    if total > 1_000_000:
        raise ValueError("Kalıcı boyut sınırı aşıldı")
    checks = dict(log_ok=audit["ok"], totals=audit["totals"], research_weights=weights,
                  distribution_bytes=dict(**parts, total=total), negative=read("negative"),
                  independent_internal=check, distribution_check=read("delivery_check"))
    return {"olcumler.csv":stream.getvalue(), "uyku.json":pretty(sleep),
            "sinirlar.json":pretty(limits), "denetim.json":pretty(checks)}


def verify_tables(out):
    for name, content in tables(out).items():
        if (ROOT/"kanit"/name).read_bytes() != content.encode("utf-8"):
            raise RuntimeError("Yayın tablosu uyuşmadı: " + name)
    print("Dört yayın tablosu doğrulandı.", flush=True)
