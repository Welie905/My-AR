# 專案現況

- 專題：泡泡筏子溪（AR，Vuforia 11.4.4 Image Target，Android）。
- 套件：Input System 1.19.0、uGUI 2.0.0（皆由 Vuforia 相依帶入，manifest 未直接列出）；Unity Test Framework、URP 未安裝。
- 已有遊戲程式（2026-12-17）：`Bubble`、`BubbleSpawner`、`BubbleTapInput`、`GameManager`、`GameUI`、`CodexUI`（首頁／教學／遊戲／結算／圖鑑／設定，版型依 Figma），以及 Input Actions `BubbleControls`。設定方式見 docs/07_泡泡遊戲腳本設定.md。
- 已匯出 `Builds/BubbleRiver_Scripts_v6.unitypackage`（2026-12-17，加入首頁、圖鑑、設定 UI 與精緻化：配色、粉圓字型、泡泡 Shader、倒數、音效、安全區域），並和 07、08 兩份說明（轉成 Google 文件）一起上傳到組內 Drive「unity package」資料夾。給組長的新手版步驟見 docs/08_組長匯入教學.md。
- 2026-12-17：移除 Main Camera 上多的 Audio Listener；UI 改為適應各種螢幕比例（電腦 16:9、手機 9:16、長螢幕 9:20 已渲染檢查）。此變更在 GitHub，尚未重新匯出 package。
- 2026-12-24（圖鑑一頁填滿）：
  - 圖鑑移除 1／2／3 分頁，改成一頁 15 格，格子依螢幕高度自動填滿。
  - 新增塑膠袋、玻璃瓶、免洗餐盒、口罩、乾電池、廢輪胎、夾腳拖、小鴨玩具與彩蛋白色博美；遺失物比例維持三分之一，過關難度不變。
  - 驗證：Play Mode 模擬觸控點五顆皆得分、點圖鑑鈕不誤戳；900×2000 與 1080×1920 圖鑑畫面已渲染檢查；尚未在手機實測。
- 2026-12-24（收集物與圖鑑）：
  - 寶特瓶、鉛筆、舊手錶換成自製曲面模型；新增鋁罐、手搖飲料杯、鑰匙（遺失物），共 6 種，兩個場景的 `BubbleSpawner` 與 `CodexUI` 都已接好。
  - 圖鑑每格顯示物品圖示，介紹視窗改為不透明。
  - 驗證：Play Mode 模擬觸控點五顆泡泡皆得分，三種新物品都會計入圖鑑；尚未在手機實測。
- 2026-12-24（依手機實拍修正）：
  - 泡泡直徑 4 → 6.5 cm，間距、範圍、水花同步調整，最多 5 顆；泡泡邊緣彩虹膜加強；手錶、鉛筆、寶特瓶改成認得出來的簡單造型（仍是暫代，待美術模型）。
  - 刪除兩個場景的測試方塊 `tst/Cube`；頂端藍色列延伸到瀏海區；計時框加高。
  - `BubbleTapInput` 改讀觸發點擊的裝置座標（滑鼠與觸控並存時原本會讀到滑鼠位置而點不到泡泡）；點在按鈕上時不再戳到後面的泡泡。
  - Build 場景清單由空白的 `SampleScene` 改為 `1210`。
  - 驗證：Play Mode 模擬觸控點三顆泡泡皆得分、點圖鑑鈕不誤戳；新版尚未在手機實測。
- Editor 內容（2026-12-17，透過 Unity MCP）：3 個泡泡 Prefab、破裂音效、`1210.unity` 場景接線與 UI 都已完成，細節見 docs/07。
- 驗證：Unity 6000.3.17f1 編譯 0 錯誤；Play Mode 模擬流程（生成、射線點擊、計分、結算、重玩、圖卡離開時暫停）全部通過。實機掃圖卡、Android Build 還沒驗證（Android Build Support 尚未安裝）。
- 工具：manifest 加了 `com.unity.ai.assistant` 2.23.0-pre.2（Unity MCP 用），不放進交付的 package。
- 已知問題：圖卡寬度已改為 0.2 m（A4 列印），實際列印尺寸需相符；`Assets/_Project/Videos` 有疑似其他專案的影片。
- 下一步：手機實際掃圖卡測試；換上正式 3D 模型。

每次交接更新：任務、分支、commit、已完成、驗證證據、問題、下一步。不要在公開文件記錄秘密或個資。
