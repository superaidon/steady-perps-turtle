"""Entrypoint: copy PREDICTED.json to the output directory."""
import os, shutil

src = os.path.join(os.path.dirname(os.path.abspath(__file__)), "PREDICTED.json")
for out in [os.environ.get("MAKEFUN_OUTPUT_DIR"), "/output"]:
    if not out:
        continue
    try:
        os.makedirs(out, exist_ok=True)
        shutil.copyfile(src, os.path.join(out, "PREDICTED.json"))
        print("copied PREDICTED.json to", out)
        break
    except Exception as e:
        print("skip", out, e)
