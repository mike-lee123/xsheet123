# -*- coding: utf-8 -*-
"""Build project.json + variants.json for 猴硐貓村篇 from the tables below.

Run from the repo root:   python projects/houtong-cats/make_project.py
Then (once the images and voices exist):   python -m xsheet build projects/houtong-cats --layout --blinks

Dialogue times here are rough; `build --layout` re-times every line from the real audio.
Re-running this script overwrites project.json and variants.json (hand edits made in the editor are lost),
so change the tables here, or stop using the script once you start fine-tuning in the editor."""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))  # repo root, for xsheet.audio


FPS = 12  # project drawing rate (project.json "fps"); lip-sync cues are computed at this rate


def has(rel):
    return os.path.exists(os.path.join(HERE, rel))
REPO = os.path.dirname(os.path.dirname(HERE))

# ------------------------------------------------------------------ voices (fal.ai MiniMax speech-2.8-hd)
TTS = "fal-ai/minimax/speech-2.8-hd"
VOICE = {
    "boss":    {"voice_id": "male-qn-badao",      "speed": 0.95, "emotion": "neutral"},  # 橘礦長: 霸氣、慢條斯理
    "tourist": {"voice_id": "male-qn-daxuesheng", "speed": 1.05, "emotion": "neutral"},  # 小佑: 大學生觀光客
    "ama":     {"voice_id": "female-chengshu",    "speed": 0.9,  "emotion": "happy"},    # 阿嬤: 成熟溫和
}

# ------------------------------------------------------------------ scripts: (char, text, emotion or None)
SCRIPTS = {
    "s1": {
        "name": ("罐罐通行稅篇", "The Can Toll"), "defaults": {"bg": "bridge", "weather": "sunny"},
        "lines": [
            ("tourist", "哇——這就是傳說中的貓村！", "happy"),
            ("boss", "站住。本礦長在此，要過橋，先繳罐罐稅。", None),
            ("tourist", "蛤？過個橋也要收過路費？", "surprised"),
            ("boss", "一人一罐，拍照另計，摸頭三罐起跳。", None),
            ("tourist", "那……只看不摸呢？", None),
            ("boss", "看也要錢。本喵的美貌不是免費的。", None),
            ("ama", "少年仔，別理牠，牠每天都這樣騙觀光客。", None),
            ("boss", "阿嬤！說好的業務機密呢！", "angry"),
            ("tourist", "好啦好啦，給你一罐……", None),
            ("boss", "成交。下一位——", "happy"),
        ],
        "smug_from": 10, "shocked": [3], "demand": [2, 4],
    },
    "s2": {
        "name": ("九份芋圓搶奪戰", "The Taro Ball Heist"), "defaults": {"bg": "jiufen", "weather": "rainy"},
        "lines": [
            ("ama", "熱騰騰的芋圓來囉——", None),
            ("tourist", "謝謝阿嬤！下雨天吃這個最對了。", "happy"),
            ("boss", "咳。這碗芋圓，看起來有點危險。", None),
            ("tourist", "哪裡危險？", "surprised"),
            ("boss", "太燙了。本礦長先幫你試吃。", None),
            ("tourist", "礦長你不是在減肥嗎！", "surprised"),
            ("boss", "所以我只吃上面那顆最大的。", None),
            ("ama", "牠上禮拜也是這樣，試吃了三碗。", None),
            ("tourist", "那你試吃的結果呢？", None),
            ("boss", "結論是……還要再試一碗。", "happy"),
        ],
        "smug_from": 10, "shocked": [6], "demand": [5],
    },
    "s3": {
        "name": ("礦坑夜間導覽篇", "The Night Mine Tour"), "defaults": {"bg": "mine", "weather": "night"},
        "lines": [
            ("boss", "各位旅客，歡迎參加礦長的夜間導覽。", None),
            ("tourist", "只有我一個旅客耶。", None),
            ("boss", "很好，包場。這條鐵道以前每天都在運煤。", None),
            ("tourist", "哇，你怎麼知道？", "surprised"),
            ("boss", "我阿公的阿公的阿公，就是這裡的捕鼠主任。", None),
            ("ama", "牠阿公明明是去年才從瑞芳搬來的。", None),
            ("boss", "……導覽到此結束，請到出口繳導覽費。", None),
            ("tourist", "出口在哪？", None),
            ("boss", "就是我的碗。", "happy"),
        ],
        "smug_from": 9, "shocked": [2], "demand": [7],
    },
}
# smug_from: the boss wears the smug face from this line (1-based) to the end.
# shocked / demand: line numbers during which the tourist looks shocked / the boss holds out a paw for payment.
# Every face set has its own open mouth, so these faces can be worn while talking.

# ------------------------------------------------------------------ layout (1920x1080; measured on bridge.png)
# stall: left post x 1203, counter top y 520, front panel down to y 918. jiufen/mine are edits of bridge.png, same stall.
COUNTER = [[1203, 520], [1920, 520], [1920, 918], [1203, 918]]
BGS = {  # id: (zh, en, file, lamps)
    "bridge": ("猴硐貓橋", "Cat bridge", "assets/bg/bridge.png", [[1520, 280, 160, 0.8], [1760, 280, 160, 0.8], [1560, 560, 420, 0.5]]),
    "bridge_night": ("猴硐貓橋（夜）", "Cat bridge (night)", "assets/bg/bridge_night.png", [[1570, 275, 170, 1.0], [1560, 560, 420, 0.6]]),
    "jiufen": ("九份茶館老街", "Jiufen lantern lane", "assets/bg/jiufen.png", [[368, 209, 150, 1.0], [598, 254, 150, 1.0], [905, 221, 150, 1.0], [1092, 183, 150, 1.0], [1560, 560, 420, 0.55]]),
    "mine":   ("礦坑舊鐵道", "Old mine railway", "assets/bg/mine.png", [[1024, 248, 180, 1.0], [460, 470, 200, 0.5], [1560, 560, 420, 0.5]]),
}

WALK = [f"walk_{i:02d}" for i in range(1, 5)]  # 4 key poses: contact, passing, contact (other leg), passing


def cels(folder, names):
    return {n: f"{folder}/{n}.png" for n in names}


BOSS_CELS = ["stand_closed", "stand_half", "stand_open", "stand_blink", "smug_closed", "smug_open",
             "demand_closed", "demand_half", "demand_open"]  # no walk yet: no script needs it
TOURIST_CELS = ["stand_closed", "stand_half", "stand_open", "stand_blink", "shocked_closed", "shocked_open"] + WALK
AMA_WORK = os.path.exists(os.path.join(HERE, "assets/characters/ama/work_a.png"))
AMA_CELS = ["stand_closed", "stand_half", "stand_open", "stand_blink"] + (["work_a", "work_b"] if AMA_WORK else [])
STRAY_SIT = os.path.exists(os.path.join(HERE, "assets/characters/stray/sit_01.png"))
STRAY_CELS = WALK + (["sit_01"] if STRAY_SIT else [])  # no sit drawing yet: the cat just walks through

FACE = {"closed": "stand_closed", "half": "stand_half", "open": "stand_open", "blink": "stand_blink"}


def characters():
    return {
        "boss": {  # 1024x1536 portrait canvas, feet at y 1474 like the tourist's baseline
            "name": "花礦長", "name_en": "Chief Hana", "x": 760, "y": 247, "scale": 0.526, "z": 45,  # crop box in tools/crops.json
            "breath": {"period": 3.2, "amp": 3, "phase": 0.6}, "sub_color": [255, 214, 150], "take": "a",
            "cels": cels("assets/characters/boss", BOSS_CELS),
            "faces": {"default": dict(FACE),
                      "smug": {"closed": "smug_closed", "open": "smug_open"},
                      "demand": {"closed": "demand_closed", "half": "demand_half", "open": "demand_open"}},
            "actions": {},
        },
        "tourist": {
            "name": "小佑", "name_en": "Yu", "x": 180, "y": 211, "scale": 0.55, "z": 60, "show": [0.4 if has("assets/characters/tourist/walk_01.png") else 0, None],
            "breath": {"period": 3.4, "amp": 2, "phase": 0.0}, "sub_color": [255, 255, 255], "take": "a",
            "cels": cels("assets/characters/tourist", TOURIST_CELS),
            "faces": {"default": dict(FACE), "shocked": {"closed": "shocked_closed", "open": "shocked_open"}},
            "actions": {
                "walk": {"frames": WALK, "hold": 3, "loop": True, "align": "average", "breath": False},  # 0.25 s per drawing at 12 fps
                "stop": {"frames": ["stand_closed"], "hold": 3, "loop": False, "align": "each"},
            },
        },
        "ama": {
            "name": "阿嬤", "name_en": "Grandma", "x": 1442, "y": 213, "scale": 0.466, "z": 10, "clip_y": 918,  # behind the counter, right of the jars
            "breath": {"period": 4.0, "amp": 2, "phase": 1.3}, "sub_color": [190, 235, 200], "take": "a",
            "cels": cels("assets/characters/ama", AMA_CELS),
            "faces": {"default": dict(FACE)},
            "actions": {"work": {"frames": ["work_a", "work_b"], "hold": 2, "loop": True, "align": "topleft"}} if AMA_WORK else {},
        },
        "stray": {
            "name": "路過的貓", "name_en": "Passing cat", "x": 1560 if STRAY_SIT else 2200, "y": 674, "scale": 0.26, "z": 30,  # feet y 930: behind Yu and the boss, above the subtitles  # 2200: rests off screen
            "show": [0, None] if has("assets/characters/stray/walk_01.png") else [99999, None],  # hidden until drawn
            "breath": {"period": 3.6, "amp": 0, "phase": 0}, "sub_color": [255, 255, 255],
            "cels": cels("assets/characters/stray", STRAY_CELS), "faces": {},
            "actions": {
                "walk": {"frames": WALK, "hold": 2, "loop": True, "align": "topleft", "bob": 2, "breath": False},
                **({"sit": {"frames": ["sit_01"], "hold": 4, "loop": False, "align": "topleft", "breath": False}}
                   if STRAY_SIT else {}),
            },
        },
    }


def script_patch(sid):
    S = SCRIPTS[sid]
    # same rules as `build --layout --lead 1.0 --gap 0.35 --tail 1.5`; real voice lengths once the mp3s exist
    walk_in = has("assets/characters/tourist/walk_01.png")
    t, lines, span = (2.8 if walk_in else 1.0), [], {}  # first line once Yu has walked in (walk 0.4-2.5 s)
    for i, (who, text, emo) in enumerate(S["lines"], 1):
        v = dict(VOICE[who]); v["emotion"] = emo or v["emotion"]
        audio = f"audio/scripts/{sid}/{i:02d}_{who}.mp3"
        line = {"id": f"{i:02d}", "char": who, "text": text, "t": round(t, 3), "audio": audio, "tts": dict(provider=TTS, **v)}
        if has(audio):  # real length and lip-sync cues, so every script variant talks, not only the default one
            from xsheet.audio import analyze
            a = analyze(os.path.join(HERE, audio), FPS)
            dur = a["dur"]; line.update(dur=a["dur"], cues=a["cues"])
        else:
            dur = max(1.0, 0.27 * len(text))  # rough guess until the voice is generated
        lines.append(line)
        span[i] = (round(t, 3), round(t + dur, 3))
        t += dur + 0.35
    end = round(t - 0.35 + 1.5, 2)
    clips = ([{"char": "ama", "action": "work", "t0": 0, "t1": 2.9}] if AMA_WORK else []) + [
             {"char": "boss", "face": "smug", "t0": span[S["smug_from"]][0], "t1": end}]
    if walk_in:  # until the walk cels exist, Yu just stands there
        clips += [{"char": "tourist", "action": "walk", "t0": 0.4, "t1": 2.5, "move": {"from": [-1000, 0]}},
                  {"char": "tourist", "action": "stop", "t0": 2.5, "t1": 2.75}]
    t0 = round(end * 0.35, 2)
    if has("assets/characters/stray/walk_01.png") and STRAY_SIT:  # walk in from the left and sit in front
        clips += [{"char": "stray", "action": "walk", "t0": t0, "t1": t0 + 7, "move": {"from": [-1880, 0]}},
                  {"char": "stray", "action": "sit", "t0": t0 + 7, "t1": end}]
    elif has("assets/characters/stray/walk_01.png"):  # walk right across the screen and out (~270 px/s)
        clips += [{"char": "stray", "action": "walk", "t0": t0, "t1": t0 + 9, "move": {"from": [-2520, 0], "to": [0, 0]}}]
    for n in S["shocked"]:
        clips.append({"char": "tourist", "face": "shocked", "t0": span[n][0], "t1": round(span[n][1] + 0.8, 2)})
    for n in S["demand"]:
        clips.append({"char": "boss", "face": "demand", "t0": span[n][0], "t1": round(span[n][1] + 0.5, 2)})
    zh, en = S["name"]
    from xsheet.audio import make_blinks
    blinks = make_blinks({"characters": characters(), "duration": end})
    return {"title": f"猴硐貓村・{zh} / {en}", "duration": end, "dialogue": lines, "clips": clips, "blinks": blinks}


def variants():
    milk = json.load(open(os.path.join(REPO, "examples", "milk-tea", "variants.json"), encoding="utf-8"))
    weather = next(s for s in milk["slots"] if s["id"] == "weather")  # light / grade / rain only, no scene-specific keys

    def opt(oid, zh, en, patch, **kw):
        return dict(id=oid, name={"zh": zh, "en": en}, patch=patch, **kw)

    scripts = {"id": "script", "name": {"zh": "劇本", "en": "Script"}, "options": [
        opt(sid, S["name"][0], S["name"][1], script_patch(sid), defaults=S["defaults"],
            desc={"zh": "換掉對白、時間軸和片長（也會帶入預設背景與天氣）", "en": "Replaces dialogue, clips and length"})
        for sid, S in SCRIPTS.items()]}
    bgs = {"id": "bg", "name": {"zh": "場景", "en": "Location"}, "options": [
        opt(k, zh, en, {"background": f, "look": {"lamps": lamps}}) for k, (zh, en, f, lamps) in BGS.items()]}
    strays = {"id": "stray", "name": {"zh": "路過的貓", "en": "Passing cat"}, "options": [
        opt(oid, zh, en, {"characters": {"stray": {"name": zh, "cels": cels(folder, STRAY_CELS)}}})
        for oid, zh, en, folder in [("tabby", "虎斑貓", "Tabby", "assets/characters/stray"),
                                    ("tuxedo", "賓士貓", "Tuxedo cat", "assets/variants/stray_tuxedo"),
                                    ("black", "黑貓", "Black cat", "assets/variants/stray_black")]]}
    boss = {"id": "boss", "name": {"zh": "礦長造型", "en": "Chief's look"}, "options": [
        opt("worker", "舊工作服（原版）", "Old work jacket", {"characters": {"boss": {"cels": cels("assets/characters/boss", BOSS_CELS)}}}),
        opt("raincoat", "黃雨衣", "Yellow raincoat", {"characters": {"boss": {"cels": cels("assets/variants/boss_raincoat", BOSS_CELS)}}}),
    ]}
    return {"slots": [scripts, weather, bgs, boss, strays]}


def project():
    P = json.load(open(os.path.join(HERE, "project.json"), encoding="utf-8"))
    P.update({"characters": characters(), "background": BGS["bridge"][2],
              "light": {"rgb": [255, 246, 232], "amount": 0.12},
              "props": [],
              "occluders": [{"id": "counter", "name": "攤位前板", "name_en": "Stall front", "poly": COUNTER, "z": 20}],
              "vertical": {"zoom": 1.0, "ease": 0.35, "lead": 0.15, "react": True, "offset_x": 0, "sub_y": 0.74, "sub_size": 64}})
    P["look"].update({"lamps": BGS["bridge"][3], "dapple_box": [0, 100, 1050, 1000]})
    P.update(script_patch("s1"))
    P["variants"] = {"script": "s1", "weather": "sunny", "bg": "bridge", "boss": "worker", "stray": "tabby"}
    V = variants()
    sunny = next(o for o in V["slots"][1]["options"] if o["id"] == "sunny")["patch"]
    for k in ("look", "light", "weather"):
        P[k].update(sunny[k])
    return P, V


if __name__ == "__main__":
    P, V = project()
    for name, data in (("project.json", P), ("variants.json", V)):
        with open(os.path.join(HERE, name), "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=1)
        print("wrote", name)
