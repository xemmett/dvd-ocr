import json
import sys
from sklearn.cluster import DBSCAN
import numpy as np

def group_texts_by_polys(json_path, eps=300, min_samples=2):
    # 1) load
    with open(json_path, 'r') as f:
        data = json.load(f)
    polys = data['rec_polys']    # list of list-of-[x,y]
    texts = data['rec_texts']
    assert len(polys) == len(texts), "polys/texts length mismatch"

    # 2) compute polygon centroids
    centroids = np.array([np.mean(poly, axis=0) for poly in polys])

    # 3) cluster
    db = DBSCAN(eps=eps, min_samples=min_samples).fit(centroids)
    labels = db.labels_

    # 4) collect texts by cluster
    clusters = {}
    for lbl, txt in zip(labels, texts):
        clusters.setdefault(lbl, []).append(txt)

    return clusters

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python cluster_polys.py data.json [eps] [min_samples]")
        sys.exit(1)

    path = sys.argv[1]
    eps = float(sys.argv[2]) if len(sys.argv) > 2 else 300
    ms = int(sys.argv[3]) if len(sys.argv) > 3 else 2

    grouped = group_texts_by_polys(path, eps=eps, min_samples=ms)
    for cid, txts in grouped.items():
        name = f"cluster {cid}" if cid >= 0 else "noise"
        print(f"\n{name}:")
        for t in txts:
            print("  •", t)
