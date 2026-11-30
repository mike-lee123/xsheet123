# 猴硐貓村篇：生圖清單與提示詞

照 `docs/ai-image-guide.md` 的規則：**每個角色先定一張基準圖，其他每一張都拿基準圖去「編輯」**，不要重新生成。
存檔路徑和檔名要跟表格一模一樣，`make_project.py` 已經把這些路徑寫進專案了。

- **Gemini App**：每次都要上傳參考圖，背景一律要求純白。下載後放進 `_gemini_inbox/<角色>/<檔名>.png`，去背、對齊、清浮水印交給匯入程式。
- **API（fal 或 Gemini API）**：可以整批自動跑，流程一樣。

**全貓世界**：所有角色都是穿衣服、兩腳站立的貓；只有路過的野貓是四腳、不穿衣服。

## 生圖順序（每一步都要先自己看過再往下）
1. ✅ 花礦長：基準圖＋8 張差分（9 張全部完成）
2. ✅ 小佑、阿嬤的基準原圖：`docs/source/cast_bases_gemini.jpg`，切成 `tourist_base.png`、`ama_base.png`
3. ✅ 小佑 6 張表情、阿嬤 6 張（表情＋舀芋圓）：來源 `docs/source/cast_grid_10.jpg`（Gemini 一張一張生、使用者拼成一張）。
   - 阿嬤的基準改用格子圖第 ⑥ 格（`a_donor_closed.jpg`）：舊的 `ama_base.png` 跟格子圖是左右相反的畫法，不能互相移植。全開嘴巴是從左右翻轉後的 `ama_base.png` 借來的。
   - Gemini 把舀芋圓的 ⑨⑩ 畫成**左右相反**，已經翻轉回來再移植。
   - 經驗：**Gemini App 的「多格圖」不穩定**，常常亂加動作；「一張只改一處」比較聽話。
4. ✅ 背景：貓橋、貓橋（夜）、九份、礦坑，四張的攤位位置完全一樣（九份、礦坑是拿 `assets/bg/bridge.png` 一張一張編輯出來的）。
5. 走路連續圖：小佑 9 張、路過的貓 9 張。
6. （選做）模板替換圖：賓士貓、黑貓、黃雨衣。

## 共用畫風（貼在每一則提示詞最前面）
```
Match the art style of the reference image exactly: warm storybook illustration, hand-drawn dark-brown outlines,
soft pastel / coloured-pencil brush texture with visible grain, muted warm colours.
No text, no logos, no watermark.
```

角色圖都要加這段：
```
Plain pure white #FFFFFF background, no floor shadow, no ground. Whole character visible head to feet,
centred, small margin above the head and below the feet. Portrait 2:3 image.
```

---

## 1. 花礦長 `assets/characters/boss/`（畫布 1024×1536）

**基準原圖改用 `docs/source/boss_base_01.jpeg`**（Gemini 生的 2400×1792 版本，比較清楚）。所有差分都拿**這一張**去 Gemini 編輯。

### 用 Gemini 做差分的方法（移植法）
Gemini 每次編輯都會重畫整張圖，連手的位置、線條都會跑掉。所以**不要直接用 Gemini 的整張圖**，只取改到的那一塊貼回基準圖：
1. 在 Gemini 上傳 `boss_base_01.jpeg`，貼上下面的差分提示詞。手跟著動了也沒關係，我們只取嘴巴或眼睛。
2. 下載後放到 `C:\Users\mikelee\Desktop\xsheet-studio\`，檔名照下表，例如 `boss_half.jpeg`。
3. 交給我處理，或自己跑：
```powershell
python projects/houtong-cats/tools/cel_tools.py transplant projects/houtong-cats/docs/source/boss_base_01.jpeg ..\boss_half.jpeg half_full.png --box 1050,640,1210,760
```
```powershell
python projects/houtong-cats/tools/cel_tools.py cut half_full.png --alpha projects/houtong-cats/docs/source/boss_base_01_cutout.png --char boss --name stand_half
```
常用的移植範圍（基準原圖的像素座標）：嘴巴 `1050,640,1210,760`；眼睛另外再量。

| 檔名 | 做法 |
|---|---|
| `stand_closed.png` | ✅ 基準原圖去背、裁成 1024×1536 |
| `stand_half.png` | 編輯：嘴巴微開 |
| `stand_open.png` | ✅ 從 Gemini 的 `boss_talk_pose_02.jpeg` 移植嘴巴（有小虎牙） |
| `stand_blink.png` | 編輯：眼睛閉上 |
| `smug_closed.png` / `smug_open.png` | 編輯：得意表情，閉嘴／張嘴 |
| `demand_closed.png` / `demand_half.png` / `demand_open.png` | 編輯：伸出一隻前掌、掌心朝上要錢，三種嘴型 |

**設定圖**（只用來審，不放進專案；存成 `docs/sheet_boss.png`，參考圖＝`docs/source/boss_v2_gemini.jpg`）
```
Using this exact cat as the reference, make a character model sheet on a plain white background, same art style.
Top row, full body, same size: front view, 3/4 view facing left, side view facing left, back view (tail visible).
Bottom row, head close-ups: mouth closed, mouth half-open (speaking), mouth wide open, eyes closed (blink),
smug half-smile, and one full-body pose holding out one front paw palm-up as if demanding payment.
Keep every detail identical: calico patches (orange left cheek, black patch on the right of the head),
white belly and muzzle, white moustache-like whiskers, dark-blue worn miner's cap with a round button,
open grey patched work jacket, worn grey ankle boots, half-lidded tired eyes with dark circles.
His signature: one small lower fang poking up over the upper lip when the mouth is closed. No text, no labels.
```
要確認的地方：色塊位置（左臉橘、頭頂右側黑）、帽子、外套補丁、靴子、虎牙。這幾處每個角度都要一致。

**差分**（編輯模式，來源圖＝`docs/source/boss_v2_gemini.jpg`；每一則後面都加上這段：）
```
Pose, outline, colours, calico patches, cap, jacket, boots, framing and position must stay identical.
Plain pure white background.
```
- `stand_closed`（換成正式版時用）：`Edit this image. Change ONLY the mouth: keep it closed but add one small lower fang poking up over the upper lip.`
- `stand_half`：`Edit this image. Change ONLY the mouth: slightly open, as if speaking; the small lower fang still shows.`
- `stand_open`：`Edit this image. Change ONLY the mouth: wide open, as if saying "ah", small pink tongue visible.`
- `stand_blink`：`Edit this image. Change ONLY the eyes: fully closed, tired curved lines. Mouth unchanged.`
- `smug_closed`：`Edit this image. Change ONLY the face: eyes narrowed in a smug, satisfied look, a lopsided closed-mouth smirk with the fang showing.`
- `smug_open`：從 `smug_closed` 編輯：`Change ONLY the mouth: open in a smug laugh. Eyes unchanged.`
- `demand_closed`：`Edit this image. Change ONLY his right front paw (on the viewer's left): held forward at chest height, palm up, as if demanding payment. The other paw stays on the belly. Face unchanged.`
- `demand_half` / `demand_open`：從 `demand_closed` 編輯，只改嘴巴（微開／張大），同 `stand_half` / `stand_open`。

> 目前的 `stand_closed.png` 閉嘴時還沒有虎牙。張嘴版已經有虎牙了；閉嘴版要不要露牙，可以等設定圖審過再決定，到時一樣用移植法補上。
>
> `docs/source/boss_talk_pose_02.jpeg` 是一手叉腰、一手比劃的嗆聲姿勢。之後可以把它做成另一組「嗆聲」表情（嗆聲閉嘴／嗆聲張嘴），在嘴硬的台詞用。

---

## 2. 小佑 `assets/characters/tourist/`（畫布 1024×1536）

基準原圖：✅ `docs/source/tourist_base.png`（橘白虎斑貓背包客，Gemini 生的，**張著嘴**）。

| 檔名 | 做法 |
|---|---|
| `stand_closed.png` | 基準原圖＋格子圖第 1 格的閉嘴 |
| `stand_half.png` / `stand_open.png` / `stand_blink.png` | 格子圖第 2、3、4 格移植嘴巴或眼睛 |
| `shocked_closed.png` / `shocked_open.png` | 格子圖第 5、6 格移植整張臉 |
| `walk_01` … `walk_04.png` | 4 格走路循環（見下方「走路」），程式重複播放 |
| `walk_stop.png` | 不用生：直接用 `stand_closed` |

**表情格子圖**：在 Gemini 上傳 `tourist_base.png`，存成 `tourist_grid.jpeg`
```
Draw a 3 x 2 grid of six pictures of THIS exact character: the same cat, the same outfit, the same pose
(one paw raised in a wave, the map in the other paw), the same size in every cell, the same art style.
Only the face changes:
1 (top left): mouth closed in a friendly smile, eyes open.
2 (top middle): mouth slightly open, as if in the middle of speaking.
3 (top right): mouth wide open, as if saying "ah".
4 (bottom left): eyes closed in a blink, mouth closed.
5 (bottom middle): dumbfounded: eyes wide with tiny pupils, mouth a small flat line, one sweat drop.
6 (bottom right): the same dumbfounded eyes, mouth dropped open in disbelief.
Plain pure white background, no floor shadow, plenty of white space between the cells.
No borders, no text, no labels, no numbers.
```
### 走路（4 張，一則訊息一張，**同一個對話**裡接著做）
8 格太多，Gemini 也畫不穩，所以只要 4 個關鍵姿勢：①③ 是腳著地（左右腳交換），②④ 是換腳經過。
程式每格停 0.25 秒循環播放，走一步 0.5 秒。②③④ 都拿**上一張的結果**去改，角色才會一致。

**① `walk_01` 跨步著地**：開新對話，上傳 `docs/source/tourist_base.png`
```
Redraw THIS exact character: the same cat, the same outfit, backpack, camera and map, the same art style,
the same size. He is now WALKING toward the viewer's RIGHT, in the same 3/4 view as the reference.
Pose CONTACT: his left leg steps forward with the heel touching the ground, his right leg is stretched
behind with only the toes on the ground. Arms swing naturally: the paw holding the map swings back, the free
paw swings forward. Mouth closed in a friendly smile.
Whole body visible head to feet, plain pure white #FFFFFF background, no floor shadow, portrait 2:3.
Output ONE single image only. No text, no labels.
```
**② `walk_02` 換腳經過**（拿 ① 改）
```
Edit this image. The same character, the same size, the same place in the picture, the same art style.
Change only the legs and arms to the PASSING pose: the left foot is flat on the ground under the body, the
right leg swings forward past it with the foot lifted a little off the ground; the body is a little higher;
both arms hang close to the sides. Still walking to the RIGHT. ONE single image only.
```
**③ `walk_03` 另一腳著地**（拿 ① 改）
```
Edit this image. The same character, the same size, the same place, the same art style.
Swap the legs: now his RIGHT leg steps forward with the heel touching the ground and his LEFT leg is behind on
its toes. Swap the arm swing too: the map paw forward, the free paw back. Still walking to the RIGHT.
ONE single image only.
```
**④ `walk_04` 另一腳經過**（拿 ③ 改）
```
Edit this image. The same character, the same size, the same place, the same art style.
Change only the legs and arms to the PASSING pose: the right foot is flat on the ground under the body, the
left leg swings forward past it with the foot lifted a little off the ground; the body is a little higher;
both arms hang close to the sides. Still walking to the RIGHT. ONE single image only.
```
**檢查**：四張都朝右、衣服配件都在（反戴帽、背包、相機、地圖），腳底大約在同一高度。差一點沒關係，我會對齊。

---

## 3. 阿嬤 `assets/characters/ama/`（畫布 1024×1536）

基準原圖：✅ `docs/source/ama_base.png`（灰虎斑奶奶貓，Gemini 生的，**張著嘴**）。

| 檔名 | 做法 |
|---|---|
| `stand_closed.png` | 基準原圖＋格子圖第 1 格的閉嘴 |
| `stand_half.png` / `stand_open.png` / `stand_blink.png` | 格子圖第 2、3、4 格移植嘴巴或眼睛 |
| `work_a.png` / `work_b.png` | 格子圖第 5、6 格移植雙手和湯勺 |

**表情＋動作格子圖**：在 Gemini 上傳 `ama_base.png`，存成 `ama_grid.jpeg`
```
Draw a 3 x 2 grid of six pictures of THIS exact character: the same grandmother cat, the same outfit
(visor, headscarf, round glasses, floral blouse, apron, sandals), the same standing pose, the same size in every cell,
the same art style.
1 (top left): paws together in front of the chest as in the reference, mouth closed in a warm smile, eyes open.
2 (top middle): same, mouth slightly open, as if in the middle of speaking.
3 (top right): same, mouth wide open, as if laughing "ah".
4 (bottom left): same, eyes closed in a blink, mouth closed.
5 (bottom middle): mouth closed, holding a metal ladle with both paws, dipped down at waist height as if scooping taro balls from a pot.
6 (bottom right): mouth closed, the same ladle lifted to chest height as if pouring into a bowl.
Plain pure white background, no floor shadow, no pot, no bowl, plenty of white space between the cells.
No borders, no text, no labels, no numbers.
```

阿嬤腰部以下會被攤位前板擋住，所以下半身畫得簡單也沒關係。

---

## 4. 路過的貓 `assets/characters/stray/`（畫布 1024×1024）

| 檔名 | 做法 |
|---|---|
| `walk_01` … `walk_04.png` | 4 格四腳走路循環，**面朝畫面右邊** |
| `sit_01.png` | 坐下，也面朝右邊 |

一隻普通的**棕色虎斑**野貓（跟阿嬤的灰虎斑、小佑的橘白、花礦長的三花都不同），不穿衣服、四腳走路。
一樣**一則訊息一張、同一個對話**接著做。

> 經驗：參考圖用花礦長的圖，Gemini 會直接畫成**花礦長在走路**（`docs/source/boss_walk_sheet_unused.jpeg`）。
> 改用沒有角色的背景 `assets/bg/bridge.png` 當畫風參考。

**⑤ `walk_01` 定裝＋第一步**：開新對話，上傳 `assets/bg/bridge.png`
```
Use the attached image ONLY as an art-style reference (it is a background with no characters).
Match its art style exactly: warm storybook illustration, hand-drawn dark-brown outlines, soft pastel /
coloured-pencil brush texture with visible grain, muted warm colours.

Draw an ordinary slim BROWN TABBY street cat: a normal cat on four legs, no clothes, no accessories,
amber eyes, tail up in a relaxed curve. Exact side view, walking toward the viewer's RIGHT.
Pose: the front-left paw reaches forward and touches the ground, the back-right paw pushes off behind.
Whole cat visible, plain pure white #FFFFFF background, no floor shadow, square 1:1 image.
Output ONE single image only. No text, no labels.
```
**⑥ `walk_02`**（拿 ⑤ 改）
```
Edit this image. The same cat, the same size, the same place, the same art style, still facing RIGHT.
Change only the legs to the next step of a walk: the legs on the near side swing under the body and pass the
far-side legs; one front paw and one back paw are lifted a little. ONE single image only.
```
**⑦ `walk_03`**（拿 ⑤ 改）
```
Edit this image. The same cat, the same size, the same place, the same art style, still facing RIGHT.
Swap the legs: now the front-RIGHT paw reaches forward and touches the ground, and the back-LEFT paw pushes
off behind. ONE single image only.
```
**⑧ `walk_04`**（拿 ⑦ 改）：貼 ⑥ 的提示詞。

**⑨ `sit_01`**（拿 ⑤ 改）
```
Edit this image. The same cat, the same size, the same art style. Now it SITS on the ground facing the
viewer's RIGHT in side view, tail wrapped around its front paws, looking content. ONE single image only.
```

---

## 5. 背景 `assets/bg/`（1920×1080，不要有人、也不要有動物）

**做法：先生貓橋，九份和礦坑拿貓橋去「編輯」**，三張的攤位位置、地面線就會一樣，共用同一個攤位前板遮擋。
一張一則訊息，每張都要自己看過再往下。

畫面上固定不動的位置（程式已經寫死，圖要配合）：
| 東西 | 位置 |
|---|---|
| 攤位前板（遮住阿嬤下半身） | 右邊 x 55%–100%、y 60%–91%：一整塊**實心**的木板，上緣是水平直線 |
| 角色腳底 | y ≈ 94%（靠近畫面下緣），左邊 55% 的地面要平、空、沒有障礙物 |
| 阿嬤 | 站在攤位**後面**，櫃檯上方要留空（不要擺高的東西擋住她的上半身） |

### ① 貓橋 `bridge.png`（上傳 `docs/source/boss_base_01.jpeg` 當畫風參考）
```
Use the attached image ONLY as an art-style reference. Do NOT draw the cat or any character from it.

Match its art style exactly: warm storybook illustration, hand-drawn dark-brown outlines, soft pastel /
coloured-pencil brush texture with visible grain, muted warm colours.

Draw an EMPTY background for a 2D animation, wide landscape 16:9.
Scene: Houtong cat village in New Taipei, Taiwan. A green mountain river valley, the grey concrete ruins of an
old coal-washing plant across the river, a footbridge railing decorated with little cat silhouettes, bright
clear daylight, soft blue sky.

Camera: straight-on front view at standing eye level, no tilt, no fisheye.
Composition (important):
- Left 55% of the picture: a flat, open paved ground in the foreground reaching all the way to the bottom edge,
  nothing standing on it, for characters to stand on later.
- Right 45%: a small wooden snack-and-cat-treat stall seen from the front. Its counter top is ONE straight
  horizontal line at about 60% of the image height. Below the counter top, a solid plain wooden front panel
  fills the space down to about 90% of the height, from the stall's left edge to the right edge of the picture.
  A few glass jars of biscuits on the counter, kept low; the space above the counter stays open (a shopkeeper
  will stand behind it later). A simple awning on top.
- NO people, NO cats, NO animals anywhere. No readable text, no signs with letters, no logos, no watermark.
```

### ② 九份 `jiufen.png`（上傳**做好的 bridge.png**）
```
Edit this image. Keep the exact same art style, camera, composition and the exact same position and size of
the stall and its counter: counter top at the same height, the wooden front panel in the same place, the
open ground on the left in the same place.

Change only the scene: Jiufen old street in Taiwan. Stone steps and a stone-paved lane, layered dark tiled
roofs, a row of red paper lanterns hanging overhead, a glimpse of distant sea between the mountains, soft
overcast light. The stall becomes a taro-ball dessert stall: steaming pots and stacked bowls on the counter,
kept low. NO people, NO cats, NO animals. No readable text, no logos.
```

### ③ 礦坑 `mine.png`（上傳**做好的 bridge.png**）
```
Edit this image. Keep the exact same art style, camera, composition and the exact same position and size of
the stall and its counter: counter top at the same height, the wooden front panel in the same place, the
open ground on the left in the same place.

Change only the scene: an old coal-mine entrance in Houtong. An arched stone tunnel mouth in a green hillside
behind the open ground, a narrow rusty rail track and one small old mine cart in the background (not in the
foreground), a work lamp on a wooden pole, calm evening light. The stall becomes a tiny miners' lunchbox kiosk
with stacked round tin lunchboxes on the counter, kept low. NO people, NO cats, NO animals. No readable text,
no logos.
```

> 經驗：② ③ 放在同一則訊息要，Gemini 會把兩張拼成一張**方形並排圖**，攤位也變小、位置不同，不能用。
> 一定要**一則訊息只要一張**，開新對話，上傳 `assets/bg/bridge.png`，提示詞最後加：
> `Output ONE single image only, wide landscape 16:9, exactly the same framing as the input image. Do not combine images.`

**看圖時檢查**：沒有貓或人（Gemini 看到「貓村」很愛畫貓）；攤位在右邊、上緣是直線；左邊地面是空的。
不用管尺寸和浮水印：放進 `docs/source/` 告訴我檔名，我會放大到 1920×1080、清掉浮水印、把櫃檯上緣對齊到 y 648，再重新擺燈光的位置。

---

## 6. （選做）模板替換圖
拿原本的**每一張**圖去編輯，檔名不變，放到新資料夾。

| 模板 | 資料夾 | 來源 | 提示詞 |
|---|---|---|---|
| 賓士貓 | `assets/variants/stray_tuxedo/` | stray 的 9 張 | `Edit this image. Replace the cat with a black-and-white tuxedo cat in exactly the same pose, size and position.` |
| 黑貓 | `assets/variants/stray_black/` | stray 的 9 張 | 同上，改成 `a sleek black cat with yellow eyes` |
| 黃雨衣 | `assets/variants/boss_raincoat/` | boss 的 9 張 | `Edit this image. Replace ONLY the jacket with a short bright-yellow fisherman's raincoat; keep the cap, boots, face and pose identical.` |

## 7. 人像版：小佑、阿嬤改成人類

花礦長和路過的貓還是貓；**小佑、阿嬤改成人類**，衣服、配件、姿勢都照原本的貓版。
做法跟貓版一樣：先生一張**基準圖**，其他表情都拿基準圖去「編輯」，只改嘴巴或眼睛，我再用移植法把那一塊貼回基準圖。
**一則訊息一張**，每個角色開一個新對話，從頭到尾都在同一個對話裡做。

存檔：下載後不用改名，跟我說「人像○○好了」，我會照時間順序認圖。順序請照下面的編號。

### 小佑（人類）：開新對話，上傳 `docs/source/ref_tourist_cat.jpg`
**H1 基準圖（閉嘴）**
```
Redraw THIS character as a HUMAN: a cheerful, friendly young Taiwanese man in his early twenties, short
dark hair, ordinary original face (not a celebrity). No cat ears, no fur, no tail, human hands.
Keep EXACTLY the same pose (one hand raised in a wave, the folded map in the other hand), the same outfit
(reversed cream baseball cap, colourful tie-dye T-shirt with an orange vest, khaki shorts, canvas sneakers,
khaki backpack with a water bottle in the side pocket, camera hanging from the neck), the same framing and
size, and the same art style: warm storybook illustration, dark-brown hand-drawn outlines, soft pastel /
coloured-pencil texture. Mouth closed in a friendly smile, eyes open.
Whole body head to feet, plain pure white #FFFFFF background, no floor shadow, portrait 2:3.
Output ONE single image only. No text, no labels.
```
接下來每一段都**接在同一個對話**、拿 H1 改（如果它拿錯張，就重新上傳 H1）：
- **H2 半開嘴**：`Edit the first man picture (H1). Change ONLY the mouth: slightly open, as if in the middle of speaking. Everything else stays exactly the same. ONE single image only.`
- **H3 全開嘴**：`Edit H1. Change ONLY the mouth: wide open, as if saying "ah!" excitedly. Everything else exactly the same. ONE single image only.`
- **H4 眨眼**：`Edit H1. Change ONLY the eyes: closed in a natural blink. Mouth closed as in H1. Everything else exactly the same. ONE single image only.`
- **H5 傻眼（閉嘴）**：`Edit H1. Change ONLY the face: dumbfounded, eyes wide open with tiny pupils, mouth a small flat line, one sweat drop on the temple. Everything else exactly the same. ONE single image only.`
- **H6 傻眼（張嘴）**：`Edit H5. Change ONLY the mouth: dropped open in disbelief. Everything else exactly the same. ONE single image only.`
- **H7 走路 4 格**：先上傳 `docs/source/tourist_walk_sheet.jpeg`，再貼：
```
Redraw these four walking poses with the HUMAN young man from H1 instead of the cat: the same outfit,
backpack, camera and map, the same art style. Keep the four poses, the order, the size and the spacing
exactly as in this sheet, one row of four, all walking to the RIGHT. Plain pure white background,
no labels, no text. ONE single image only.
```

### 阿嬤（人類）：開新對話，上傳 `docs/source/ref_ama_cat.jpg`
**A1 基準圖（閉嘴）**
```
Redraw THIS character as a HUMAN: a warm, smiling Taiwanese grandmother around seventy, plump, rosy
cheeks, laugh lines, short grey permed hair under the headscarf, ordinary original face (not a celebrity).
No cat ears, no fur, no tail, human hands.
Keep EXACTLY the same pose (hands together in front of the chest), the same outfit (beige sun visor over a
purple floral headscarf, round reading glasses, yellow blouse with red flowers, dark-navy floral apron with
pockets, dark loose trousers, slippers), the same framing and size, and the same art style: warm storybook
illustration, dark-brown hand-drawn outlines, soft pastel / coloured-pencil texture.
Mouth closed in a warm smile, eyes open.
Whole body head to feet, plain pure white #FFFFFF background, no floor shadow, portrait 2:3.
Output ONE single image only. No text, no labels.
```
- **A2 半開嘴**：`Edit the first grandmother picture (A1). Change ONLY the mouth: slightly open, as if in the middle of speaking. Everything else exactly the same. ONE single image only.`
- **A3 全開嘴**：`Edit A1. Change ONLY the mouth: wide open, laughing "ah". Everything else exactly the same. ONE single image only.`
- **A4 眨眼**：`Edit A1. Change ONLY the eyes: closed in a natural blink. Everything else exactly the same. ONE single image only.`
- **A5 舀（低）**：`Edit A1. Change ONLY the arms and hands: she holds a metal ladle with both hands, dipped down at waist height as if scooping taro balls from a pot. Face, body and outfit exactly the same, no pot, no bowl. ONE single image only.`
- **A6 舀（高）**：`Edit A5. Change ONLY the arms: the same ladle lifted to chest height as if pouring into a bowl. Everything else exactly the same. ONE single image only.`

阿嬤腰部以下會被攤位擋住，下半身畫得簡單沒關係。

**進度（2026-11-30）**：✅ 小佑 H1–H7 全部（`docs/source/hy_*`）；✅ 阿嬤 A1–A4（`docs/source/ha_*`，Gemini 拼成 2×3 一張）。
❌ A5、A6 臉上手上留著虎斑條紋、A6 還左右相反 → 要重生。重生時開新對話，上傳**處理好的人像基準** `docs/source/ha_1_base.jpg`，用下面兩段：
- **A5 重生**：`Edit this image of a HUMAN grandmother. Change ONLY her arms and hands: she holds a metal ladle with both hands, dipped down at waist height as if scooping from a pot. Human skin only, NO stripes, NO fur. Face, body, outfit and facing direction exactly the same. No pot, no bowl. ONE single image only, no labels.`
- **A6 重生**（接在 A5 後面）：`Edit the previous image. Change ONLY the arms: the same ladle lifted to chest height as if pouring into a bowl. Human skin only, NO stripes. Same facing direction, everything else exactly the same. ONE single image only, no labels.`

---

## 檢查清單
- [ ] 同一個角色的每一張疊起來不會跳：只有嘴巴、眼睛或手在動。
- [ ] 背景是純白（之後去背），沒有地上的影子。
- [ ] 花礦長的色塊每一張都一樣：左臉橘、頭頂右側黑。
- [ ] 小佑走路圖的腳底都在同一條線上。
- [ ] 三張背景的櫃檯上緣大約都在 60% 高度。
- [ ] 完成後跑 `python -m xsheet validate projects/houtong-cats`，不能有 missing file。

## 數量
| 類別 | 張數 |
|---|---|
| 必要：花礦長 8（基準圖已有）、小佑 15、阿嬤 6、路過的貓 9、背景 3 | **41** |
| 審稿用：花礦長設定圖 | 1 |
| 選做模板：賓士貓 9、黑貓 9、黃雨衣 9 | 27 |
