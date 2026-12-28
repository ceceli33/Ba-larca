"""DK-T05/09. Her yarım saniyeyi hemen özetler; 125 kalıcı özet. Kayıt baytlarını yeniden karşılaştırır."""
from akis import draw, sensor, extract, np, json, Path, time, sys, resource
from bellek import RelativeRing,encode
import platform, tracemalloc
def run(folder):
    cfg=json.loads((folder/'oran_esik.json').read_text())['4']
    reference=(folder/'oran_4096.avb').read_bytes()
    a,b=[np.random.default_rng(s) for s in np.random.SeedSequence(1001).spawn(5)[:2]]
    memory=RelativeRing(4,126,cfg); ms=[];total=0
    peak_data=0
    for step in range(125):
        image,wave=sensor(draw(a),b)
        total+=image.nbytes+wave.nbytes
        t=time.process_time_ns()
        memory.put(extract(image,wave),step)
        ms.append((time.process_time_ns()-t)/1e6)
        del image,wave
    assert total==50000000 and memory.dump()==reference
    # Ağır ölçüm kodu CPU zamanının dışında. Geçici diziler için ayrı kısa çalışma.
    img,wav=sensor(draw(a),b)
    tracemalloc.start()
    for step in range(12):memory.put(extract(img,wav),125+step)
    peak_data=tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    check=RelativeRing.load(reference)
    t,f,x=check.rows(); assert len(t)==125 and (f==3).all()
    flat=check.recall(np.zeros(24),'image')
    checks=0
    for pos in range(len(reference)):
        changed=bytearray(reference);changed[pos]^=1
        try: RelativeRing.load(changed)
        except ValueError: checks+=1
    assert checks==4096
    q=RelativeRing(4,126,cfg)
    for j in range(2):q.put(x[0],j)
    assert q.recall(x[0,:24],'image') is None
    errors=[check.recall(None,'audio'),check.recall(np.full(24,np.nan),'image'),check.recall(np.full(32,np.inf),'audio')]
    assert all(m is None for m in errors)
    out=dict(raw_bytes=total,bank_bytes=len(reference),step_count=125,stream_equals_batch=True,
        stored_ticks=[0,124],last_frame_time_s=62.0,window_duration_s=62.5,median_cpu_ms=float(np.median(ms)),
        p95_cpu_ms=float(np.quantile(ms,.95)),total_cpu_ms=float(sum(ms)),peak_traced_extra_bytes=int(peak_data),
        process_peak_kib_linux=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,machine=platform.machine(),
        rejects_missing_nan_inf=3,tied_rejected=True,corrupt_rejected=checks,flat_accepted=flat is not None,
        query0_image_hex=encode(x[0,:24],4).hex(),query0_audio_hex=encode(x[0,24:],4).hex())
    print(out)
    (folder/'akis_tek.json').write_text(json.dumps(out,indent=2))
if __name__=='__main__':run(Path(sys.argv[1]))
