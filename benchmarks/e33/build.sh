#!/usr/bin/env bash
# From repository root in WSL. Requires Ubuntu python3-venv, build-essential,
# pkg-config, libzstd-dev, git, curl, cmake. Use a fresh environment.
set -eu
python3 -m venv ~/e33
source ~/e33/bin/activate
pip install -r results/e3_3/manifests/wsl.txt
mkdir -p tmp/e33/CxxUtils
cd tmp/e33
clone() {
    if [ ! -d "$2/.git" ]; then
        git clone --no-checkout "https://github.com/$1.git" "$2"
    fi
    git -C "$2" checkout --detach "$3"
}
clone szcompressor/SZ3 SZ3 28387bee81d54f00d4644b1e3f52424b1dcafcc1
clone JLiu-1/QPET QPET a80e6861fc15e7a66eb1f36b6172911a541b9d3c
clone JLiu-1/QPET-Artifact QPET-Artifact 3e0c72331684a42870c9756ddb4a2989e350fd15
for p in Root/FloatCompressor.cxx CxxUtils/FloatCompressor.h; do
    curl -fsSL --max-time 60 "https://gitlab.cern.ch/atlas/athena/-/raw/release/24.0.21/Control/CxxUtils/$p" -o "CxxUtils/${p##*/}"
done
echo '4ddfa24f3bc8b42fbc5e34dd67bf680844164bab6567c5ce69347eb93c0b6d5c  CxxUtils/FloatCompressor.cxx
2154107ca8e04a32f34706f59def0685ca7974435803c2fbe95063f4fecabede  CxxUtils/FloatCompressor.h' | sha256sum -c -
cmake -S QPET -B ~/e33/build -DQPET_WITH_SZO=OFF -DQPET_WITH_ZFP=OFF -DQPET_WITH_SPERR=OFF -DQPET_SZ3_SOURCE_DIR="$PWD/SZ3"
cmake --build ~/e33/build --target qpet_c -j2
cd ../..
g++ -std=c++20 -shared -O3 -fPIC -fopenmp -I tmp/e33 -I ~/e33/build/deps/include benchmarks/e33/bridge.cpp tmp/e33/CxxUtils/FloatCompressor.cxx -lzstd -o ~/e33/bridge.so
sha256sum ~/e33/bridge.so ~/e33/build/python/qpet/libqpet_c.so
curl -fsSL --max-time 600 https://zenodo.org/records/18481928/files/boa-constrictor-1.2.1.zip -o tmp/e33/boa.zip
echo '06e415a1707b34ecd934c76da6bce22d76ef801abfb98f67f422cdb0baeac634  tmp/e33/boa.zip' | sha256sum -c -
python - <<'PY'
import zipfile
from pathlib import Path
p=Path.home()/"e33/boa"
p.mkdir(exist_ok=True)
with zipfile.ZipFile("tmp/e33/boa.zip") as z:
    for name in ("model.py","codec.py","experiments/cms_experiment/cms_experiment_final_model_fp32.pt"):
        (p/Path(name).name).write_bytes(z.read("boa-constrictor-1.2.1/"+name))
PY
python3 -m venv ~/e33/boa/v
~/e33/boa/v/bin/pip install --extra-index-url https://download.pytorch.org/whl/cpu -r results/e3_3/manifests/boa.txt
