# -*- coding: utf-8 -*-
"""Bring rendered episodes up to a target loudness (two-pass EBU R128 loudnorm), video stream copied.

  python projects/houtong-cats/tools/loudness.py [--lufs -14] [--tp -1.0] file.mp4 ...

The original is kept in out/_quiet/ the first time, and every later run starts from that copy, so running it
twice does not stack gain. xsheet renders land around -19 LUFS, which is quiet on phone and laptop speakers.
"""
import argparse, json, os, re, shutil, subprocess


def measure(path, flt):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-af", flt, "-f", "null", "-"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    return r.stderr


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="+"); ap.add_argument("--lufs", type=float, default=-14.0)
    ap.add_argument("--tp", type=float, default=-1.0)
    a = ap.parse_args()
    for f in a.files:
        keep = os.path.join(os.path.dirname(os.path.abspath(f)), "_quiet", os.path.basename(f))
        if not os.path.exists(keep):
            os.makedirs(os.path.dirname(keep), exist_ok=True); shutil.copy2(f, keep)
        base = f"loudnorm=I={a.lufs}:TP={a.tp}:LRA=11"
        err = measure(keep, base + ":print_format=json")
        m = json.loads(re.findall(r"\{[^{}]*\"input_i\"[^{}]*\}", err)[-1])
        flt = (f"{base}:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}"
               f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", keep, "-c:v", "copy", "-af", flt,
                        "-ar", "44100", "-c:a", "aac", "-b:a", "192k", f], check=True)
        s = measure(f, "ebur128=peak=true")
        s = s[s.rfind("Summary"):]
        i = re.search(r"I:\s+(-?[\d.]+) LUFS", s).group(1); p = re.search(r"Peak:\s+(-?[\d.]+) dBFS", s).group(1)
        print(f"{os.path.basename(f)}: {m['input_i']} -> {i} LUFS, true peak {p} dBFS")


if __name__ == "__main__":
    main()
