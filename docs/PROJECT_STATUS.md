# 專案現況

- 專題：泡泡筏子溪（AR，Vuforia 11.4.4 Image Target，Android）。
- 套件：Input System 1.19.0、uGUI 2.0.0（皆由 Vuforia 相依帶入，manifest 未直接列出）；Unity Test Framework、URP 未安裝。
- 已有遊戲程式（2026-12-17）：`Bubble`、`BubbleSpawner`、`BubbleTapInput`、`GameManager`、`GameUI`，以及 Input Actions `BubbleControls`。設定方式見 docs/07_泡泡遊戲腳本設定.md。
- 已匯出 `Builds/BubbleRiver_Scripts_v1.unitypackage`（2026-12-17），並和 07、08 兩份說明（轉成 Google 文件）一起上傳到組內 Drive「unity package」資料夾。給組長的新手版步驟見 docs/08_組長匯入教學.md。
- Editor 內容（2026-12-17，透過 Unity MCP）：3 個泡泡 Prefab、破裂音效、`1210.unity` 場景接線與 UI 都已完成，細節見 docs/07。
- 驗證：Unity 6000.3.17f1 編譯 0 錯誤；Play Mode 模擬流程（生成、射線點擊、計分、結算、重玩、圖卡離開時暫停）全部通過。實機掃圖卡、Android Build 還沒驗證（Android Build Support 尚未安裝）。
- 工具：manifest 加了 `com.unity.ai.assistant` 2.23.0-pre.2（Unity MCP 用），不放進交付的 package。
- 已知問題：`1210.xml` 圖卡寬度是 0.03 m，企劃書寫的是 A4 0.21 m，需要統一；`Assets/_Project/Videos` 有疑似其他專案的影片。
- 下一步：Export Package 交給組長；圖卡資料庫寬度改成實際列印尺寸後，微調 Spawner 範圍；換上正式 3D 模型。

每次交接更新：任務、分支、commit、已完成、驗證證據、問題、下一步。不要在公開文件記錄秘密或個資。
