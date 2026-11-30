# -*- coding: utf-8 -*-
"""Build the branching web game into game/site/ (static files for GitHub Pages).

    python projects/houtong-cats/game/build.py

The story graph below is the single source; STORY.md is its readable copy. For every line this script
copies the voice (loudness-matched, -16 LUFS), computes mouth cues with xsheet's own analyzer, and writes
site/story.json. Character cels are pre-scaled to their on-screen size and saved as WebP.
"""
import json, os, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
sys.path.insert(0, os.path.dirname(os.path.dirname(PROJ)))
from PIL import Image  # noqa: E402
from xsheet.audio import analyze  # noqa: E402

SITE = os.path.join(HERE, "site")
FPS = 12


def L(char, text, audio, face=None):
    return {"char": char, "text": text, "audio": audio, "face": face}


S1, S2, S3, G = "audio/scripts/s1/", "audio/scripts/s2/", "audio/scripts/s3/", "audio/game/"

NODES = {
    "start": {"bg": "bridge", "walk_in": True, "lines": [
        L("tourist", "哇——這就是傳說中的貓村！", S1 + "01_tourist.mp3"),
        L("boss", "站住。本礦長在此，要過橋，先繳罐罐稅。", S1 + "02_boss.mp3", "demand"),
        L("tourist", "蛤？過個橋也要收過路費？", S1 + "03_tourist.mp3", "shocked"),
        L("boss", "一人一罐，拍照另計，摸頭三罐起跳。", S1 + "04_boss.mp3", "demand"),
        L("tourist", "那……只看不摸呢？", S1 + "05_tourist.mp3"),
        L("boss", "看也要錢。本喵的美貌不是免費的。", S1 + "06_boss.mp3", "smug")],
        "choices": [["乖乖給罐罐", "pay"], ["討價還價", "haggle"], ["偷偷繞路", "sneak"]],
        "prompt": "小佑要怎麼辦？"},
    "pay": {"bg": "bridge", "lines": [
        L("tourist", "好啦好啦，給你一罐……", S1 + "09_tourist.mp3"),
        L("boss", "罐罐收下了。要不要加購摸頭？今天特價，三罐。", G + "g01_boss.mp3", "smug")],
        "choices": [["加購摸頭（三罐）", "e1"], ["不用了，謝謝", "e2"]], "prompt": "要加購摸頭嗎？"},
    "e1": {"bg": "bridge", "ending": 1, "lines": [
        L("tourist", "好，三罐就三罐！", G + "g02_tourist.mp3"),
        L("boss", "……嗯，手法不錯。本礦長宣布，你是貓村的榮譽村民。", G + "g03_boss.mp3", "smug"),
        L("ama", "哎唷，牠很少這樣說的喔。", G + "g04_ama.mp3")]},
    "e2": {"bg": "bridge", "ending": 2, "lines": [
        L("tourist", "不用了，謝謝。", G + "g05_tourist.mp3"),
        L("boss", "成交。下一位——", S1 + "10_boss.mp3", "smug")]},
    "haggle": {"bg": "bridge", "lines": [
        L("tourist", "一罐太貴了啦，算半罐好不好？", G + "g06_tourist.mp3"),
        L("boss", "本礦長不接受殺價。", G + "g07_boss.mp3", "demand")],
        "choices": [["拿芋圓交換", "e3"], ["請阿嬤評評理", "e4"]], "prompt": "還有什麼辦法？"},
    "e3": {"bg": "bridge", "ending": 3, "lines": [
        L("tourist", "不然……我請你吃芋圓？", G + "g08_tourist.mp3"),
        L("boss", "太燙了。本礦長先幫你試吃。", S2 + "05_boss.mp3", "smug"),
        L("ama", "牠上禮拜也是這樣，試吃了三碗。", S2 + "08_ama.mp3"),
        L("boss", "結論是……還要再試一碗。", S2 + "10_boss.mp3", "smug")]},
    "e4": {"bg": "bridge", "ending": 4, "lines": [
        L("ama", "少年仔，別理牠，牠每天都這樣騙觀光客。", S1 + "07_ama.mp3"),
        L("boss", "阿嬤！說好的業務機密呢！", S1 + "08_boss.mp3", "demand"),
        L("ama", "這樣啦，你幫阿嬤顧攤一下午，牠的稅阿嬤幫你出。", G + "g09_ama.mp3")]},
    "sneak": {"bg": "bridge", "lines": [
        L("tourist", "（小聲）我從旁邊繞過去好了……", G + "g10_tourist.mp3"),
        L("boss", "想逃稅？喵——！兄弟們，有人逃稅！", G + "g11_boss.mp3", "demand")],
        "choices": [["拔腿就跑", "e5"], ["跟著路過的虎斑貓", "e6"]], "prompt": "快決定！"},
    "e5": {"bg": "bridge", "ending": 5, "lines": [
        L("tourist", "哇啊啊——怎麼越跑貓越多！", G + "g12_tourist.mp3", "shocked"),
        L("boss", "逃稅罰款，一人十罐。", G + "g13_boss.mp3", "demand")]},
    "e6": {"bg": "bridge", "stray": True, "ending": 6, "lines": [
        L("tourist", "這隻虎斑貓……要帶我去哪裡？", G + "g14_tourist.mp3", "shocked"),
        dict(L("boss", "各位旅客，歡迎參加礦長的夜間導覽。", S3 + "01_boss.mp3", "smug"), bg="mine"),
        L("tourist", "只有我一個旅客耶。", S3 + "02_tourist.mp3"),
        L("boss", "……導覽到此結束，請到出口繳導覽費。", S3 + "07_boss.mp3", "demand"),
        L("tourist", "出口在哪？", S3 + "08_tourist.mp3"),
        L("boss", "就是我的碗。", S3 + "09_boss.mp3", "smug")]},
}

ENDINGS = {
    1: ["🏅", "榮譽村民", "好結局", "以後過橋免稅（只限星期二）。"],
    2: ["🚶", "下一位——", "普通結局", "你平安過橋，但總覺得錯過了什麼。"],
    3: ["🍠", "芋圓破產", "搞笑結局", "你請了五碗芋圓，橋還是沒過。"],
    4: ["🧑‍🍳", "阿嬤的打工仔", "搞笑結局", "你賣了一下午芋圓，礦長一直在旁邊試吃。"],
    5: ["🐾", "貓群包圍", "壞結局", "你繳了十罐，還被每一隻貓都踩過一次。"],
    6: ["🔦", "礦坑的祕密", "隱藏結局", "繞了一大圈，還是要繳罐罐。"],
}

BGS = {"bridge": "assets/bg/bridge.png", "mine": "assets/bg/mine.png"}
CAST = ["ama", "boss", "stray", "tourist"]


def scaled_cels(P):
    """Every cel at its on-screen size, WebP. Returns the char layout the game needs."""
    out = {}
    for cid in CAST:
        C = P["characters"][cid]
        d = os.path.join(SITE, "img", cid); os.makedirs(d, exist_ok=True)
        cels = {}
        for name, rel in C["cels"].items():
            src = os.path.join(PROJ, rel)
            if not os.path.exists(src):
                continue
            im = Image.open(src).convert("RGBA")
            w, h = round(im.width * C["scale"]), round(im.height * C["scale"])
            im.resize((w, h), Image.LANCZOS).save(os.path.join(d, name + ".webp"), "WEBP", quality=88, method=6)
            cels[name] = f"img/{cid}/{name}.webp"
        out[cid] = {"name": C["name"], "x": C["x"], "y": C["y"], "z": C["z"], "clip_y": C.get("clip_y"),
                    "breath": C.get("breath", {}), "faces": C.get("faces", {}), "cels": cels,
                    "color": "rgb(%d,%d,%d)" % tuple(C.get("sub_color", [255, 255, 255])),
                    "walk": (C.get("actions", {}).get("walk") or {}).get("frames")}
    return out


def voice(rel):
    """Loudness-matched copy of one line plus its mouth cues."""
    src = os.path.join(PROJ, rel)
    name = rel.replace("audio/", "").replace("/", "_")
    dst = os.path.join(SITE, "voice", name)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-af", "loudnorm=I=-16:TP=-1.5:LRA=11",
                    "-ar", "44100", "-ac", "1", "-b:a", "96k", dst], check=True)
    a = analyze(dst, FPS)
    return f"voice/{name}", a["dur"], a["cues"]


def main():
    P = json.load(open(os.path.join(PROJ, "project.json"), encoding="utf-8"))
    for sub in ("img", "voice", "bg"):
        shutil.rmtree(os.path.join(SITE, sub), ignore_errors=True)
        os.makedirs(os.path.join(SITE, sub))
    for k, rel in BGS.items():
        Image.open(os.path.join(PROJ, rel)).convert("RGB").save(os.path.join(SITE, "bg", k + ".jpg"), quality=86)
    chars = scaled_cels(P)
    nodes = {}
    for nid, n in NODES.items():
        n = dict(n); lines = []
        for ln in n["lines"]:
            ln = dict(ln); ln["audio"], ln["dur"], ln["cues"] = voice(ln["audio"])
            lines.append(ln)
        n["lines"] = lines; nodes[nid] = n
    data = {"size": P["size"], "bgs": {k: f"bg/{k}.jpg" for k in BGS}, "chars": chars, "nodes": nodes,
            "endings": {str(k): dict(zip(["icon", "title", "kind", "text"], v)) for k, v in ENDINGS.items()}}
    with open(os.path.join(SITE, "story.json"), "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, separators=(",", ":"))
    total = sum(os.path.getsize(os.path.join(r, x)) for r, _, fs in os.walk(SITE) for x in fs)
    print(f"{len(nodes)} nodes, {sum(len(n['lines']) for n in nodes.values())} lines, site {total / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
