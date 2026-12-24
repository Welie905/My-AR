using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Events;
using UnityEngine.UI;

/// <summary>
/// 依 GameManager 狀態切換畫面（版型依 Figma「互動設計作業」）：
/// S0 首頁 → S1 玩法教學 → S2 遊戲（掃描提示、倒數、圖鑑、設定）→ S2-1 結算彈窗；S3 圖鑑。
/// 文字使用 uGUI Text（Legacy），中文可直接顯示，不需另做 TMP 中文字型。
/// </summary>
public class GameUI : MonoBehaviour
{
    [SerializeField] private GameManager game;

    [Header("面板")]
    [SerializeField] private GameObject menuPanel;       // S0 首頁
    [SerializeField] private GameObject howToPanel;      // S1 玩法教學
    [SerializeField] private GameObject hudPanel;        // S2 遊戲畫面（上方列、倒數、圖鑑按鈕）
    [SerializeField] private GameObject scanHintPanel;   // S2 中間的「請對準圖卡」
    [SerializeField] private GameObject resultPanel;     // S2-1 結算彈窗
    [SerializeField] private GameObject codexPanel;      // S3 圖鑑（掛 CodexUI）
    [SerializeField] private GameObject settingsPanel;   // 遊戲中的設定視窗

    [SerializeField] private ScreenWipe wipe;            // 換頁的水波動畫；留空就直接切換

    [Header("遊戲中")]
    [SerializeField] private Text timerText;
    [SerializeField] private Text scoreText;
    [SerializeField] private Text lostItemsText;            // 「遺失物 1/2」，讓玩家知道離過關多近
    [SerializeField] private Graphic timerBox;              // 最後幾秒變色、跳動
    [SerializeField] private Color timerWarningColor = new Color(1f, 0.784f, 0.239f); // 不用紅色：會跟 AR 的夕陽糊在一起
    [SerializeField] private Color timerWarningInk = new Color(0.063f, 0.188f, 0.184f); // 警告時的數字與圖示
    [SerializeField] private Graphic timerIcon;
    [SerializeField] private int warningSeconds = 10;
    [SerializeField] private GameObject countdownPanel;     // 「3、2、1、開始！」
    [SerializeField] private Text countdownText;
    [SerializeField] private GameObject codexBadge;         // 圖鑑按鈕上的「NEW」

    [Header("結算")]
    [SerializeField] private Text resultTitleText;
    [SerializeField] private Text resultScoreText;
    [SerializeField] private Text resultHintText;           // 標題下的一行說明
    [SerializeField] private Text resultItemsText;          // 「遺失物 2 件・廢棄物 5 件」
    [SerializeField] private RectTransform resultItemContainer; // 這次撿到的貼紙，每種一格
    [SerializeField] private GameObject resultItemTemplate;     // 停用的格子範本：底下要有 Image "Icon" 與 Text "Count"
    [SerializeField] private Text ecoFactText;
    [SerializeField] private string passMessage = "過關！";
    [SerializeField] private string failMessage = "差一點！";
    [SerializeField] private string passHint = "請向工作人員出示這個畫面蓋章";
    [SerializeField] private string failHint = "再戳一次，把筏子溪撿乾淨";
    [SerializeField] private RectTransform resultStamp;     // 過關時蓋下來的印章
    [SerializeField] private float scoreCountUpTime = 1f;

    [Header("結算的水色")]
    [SerializeField] private RiverScene river;            // 留空 = 水色固定
    [SerializeField] private Graphic[] resultWater;       // 下半部的水
    [SerializeField] private Color resultMudColor = new Color(0.29f, 0.255f, 0.15f);

    [Header("音效（都可留空）")]
    [SerializeField] private AudioSource sfx;
    [SerializeField] private AudioClip countdownBeep;
    [SerializeField] private AudioClip countdownGo;
    [SerializeField] private AudioClip timerTick;
    [SerializeField] private AudioClip passSound;
    [SerializeField] private AudioClip failSound;
    [SerializeField] private AudioClip codexNewSound;
    [SerializeField] private AudioClip wipeSound;       // 換頁水聲，跟 ScreenWipe 的節奏一起漲退
    [SerializeField, Range(0f, 1f)] private float wipeVolume = 0.5f;
    [SerializeField] private AudioClip stickerSound;    // 結算貼紙貼上的聲音

    [Header("首頁按鈕")]
    [SerializeField] private Button startButton;
    [SerializeField] private Button howToButton;
    [SerializeField] private Button menuQuitButton;
    [SerializeField] private Button howToBackButton;
    [SerializeField] private Button howToStartButton;    // 看完玩法直接開始

    [Header("遊戲按鈕")]
    [SerializeField] private Button gameBackButton;      // 左上「返回」：回首頁
    [SerializeField] private Button settingsButton;
    [SerializeField] private Button codexButton;
    [SerializeField] private Button codexBackButton;

    [Header("設定視窗按鈕")]
    [SerializeField] private Button settingsResumeButton;
    [SerializeField] private Button settingsMenuButton;
    [SerializeField] private Button settingsQuitButton;

    [Header("結算按鈕")]
    [SerializeField] private Button resultRestartButton; // 彈窗中間「返回」：回到掃描再玩一次
    [SerializeField] private Button resultMenuButton;    // 左上「返回」：回首頁

    private readonly List<(Button button, UnityAction action)> bindings = new List<(Button, UnityAction)>();
    private Color timerNormalColor, timerTextColor, timerIconColor;
    private int scoreFontSize;
    private int lastBeep = -1;
    private int lastTick = -1;
    private float goShownUntil;
    private Color[] resultWaterColors; // 場景裡原本的顏色 = 最乾淨的樣子
    private Coroutine resultRoutine;

    private void Awake()
    {
        if (timerBox != null) timerNormalColor = timerBox.color;
        if (timerText != null) timerTextColor = timerText.color;
        if (timerIcon != null) timerIconColor = timerIcon.color;
        if (resultScoreText != null) scoreFontSize = resultScoreText.fontSize;
    }

    private void OnEnable()
    {
        if (game == null)
        {
            Debug.LogError($"{name}: GameUI 未指派 GameManager。", this);
            enabled = false;
            return;
        }
        game.StateChanged += OnStateChanged;
        game.ScoreChanged += RefreshScore;
        game.Discovered += OnDiscovered;

        Bind(startButton, () => Switch(true, game.Restart));
        Bind(howToButton, () => Switch(true, () => ShowHowTo(true)));
        Bind(howToBackButton, () => Switch(false, () => ShowHowTo(false)));
        Bind(howToStartButton, () => Switch(true, game.Restart));
        Bind(menuQuitButton, QuitApp);
        Bind(gameBackButton, () => Switch(false, game.ReturnToMenu));
        Bind(settingsButton, () => ShowSettings(true));
        Bind(settingsResumeButton, () => ShowSettings(false));
        Bind(settingsMenuButton, () => Switch(false, game.ReturnToMenu));
        Bind(settingsQuitButton, QuitApp);
        Bind(codexButton, () => Switch(true, () => ShowCodex(true)));
        Bind(codexBackButton, () => Switch(false, () => ShowCodex(false)));
        Bind(resultRestartButton, () => Switch(true, game.Restart));
        Bind(resultMenuButton, () => Switch(false, game.ReturnToMenu));

        Refresh();
    }

    private void OnDisable()
    {
        if (game != null)
        {
            game.StateChanged -= OnStateChanged;
            game.ScoreChanged -= RefreshScore;
            game.Discovered -= OnDiscovered;
        }
        foreach ((Button button, UnityAction action) in bindings) button.onClick.RemoveListener(action);
        bindings.Clear();
    }

    private void Bind(Button button, UnityAction action)
    {
        if (button == null) return;
        button.onClick.AddListener(action);
        bindings.Add((button, action));
    }

    private void Update()
    {
        GameState state = game.State;
        if (state == GameState.Playing) UpdateTimer();
        if (state == GameState.Countdown) UpdateCountdown();
        if (countdownPanel != null && countdownPanel.activeSelf && state == GameState.Playing && Time.time > goShownUntil)
            countdownPanel.SetActive(false);

        // 遊戲中圖卡離開畫面也顯示掃描提示，並輕輕呼吸提醒
        bool showHint = state == GameState.WaitingForTarget
            || ((state == GameState.Playing || state == GameState.Countdown) && !game.IsTargetVisible);
        if (scanHintPanel != null)
        {
            if (scanHintPanel.activeSelf != showHint) scanHintPanel.SetActive(showHint);
            if (showHint) scanHintPanel.transform.localScale = Vector3.one * (1f + Mathf.Sin(Time.time * 3f) * 0.04f);
        }

        if (codexBadge != null)
        {
            bool badge = game.HasUnseenDiscovery && (codexPanel == null || !codexPanel.activeSelf);
            if (codexBadge.activeSelf != badge) codexBadge.SetActive(badge);
            if (badge) codexBadge.transform.localScale = Vector3.one * (1f + Mathf.Abs(Mathf.Sin(Time.time * 4f)) * 0.15f);
        }
    }

    private void UpdateTimer()
    {
        int seconds = Mathf.CeilToInt(game.TimeLeft);
        if (timerText != null) timerText.text = $"{seconds / 60:00}:{seconds % 60:00}";
        bool warning = seconds <= warningSeconds && game.IsRunning;
        if (timerText != null) timerText.color = warning ? timerWarningInk : timerTextColor;
        if (timerIcon != null) timerIcon.color = warning ? timerWarningInk : timerIconColor;
        if (timerBox != null)
        {
            timerBox.color = warning ? timerWarningColor : timerNormalColor;
            float pulse = warning ? 1f + (1f - (game.TimeLeft % 1f)) * 0.08f : 1f;
            timerBox.transform.localScale = new Vector3(pulse, pulse, 1f);
        }
        if (warning && seconds != lastTick)
        {
            lastTick = seconds;
            Play(timerTick);
        }
    }

    private void UpdateCountdown()
    {
        int n = Mathf.CeilToInt(game.CountdownLeft);
        if (countdownPanel != null && !countdownPanel.activeSelf) countdownPanel.SetActive(true);
        if (countdownText != null)
        {
            countdownText.text = n.ToString();
            float k = 1f - (game.CountdownLeft % 1f);   // 每個數字從大縮到正常
            countdownText.transform.localScale = Vector3.one * Mathf.Lerp(1.6f, 1f, Mathf.Clamp01(k * 3f));
        }
        if (n != lastBeep && game.IsTargetVisible)
        {
            lastBeep = n;
            Play(countdownBeep);
        }
    }

    private void OnDiscovered(string itemName) => Play(codexNewSound);

    private void Play(AudioClip clip)
    {
        if (sfx != null && clip != null) sfx.PlayOneShot(clip);
    }

    private void Refresh()
    {
        GameState state = game.State;
        SetActive(menuPanel, state == GameState.Menu);
        SetActive(howToPanel, false);
        SetActive(hudPanel, state == GameState.WaitingForTarget || state == GameState.Countdown || state == GameState.Playing);
        SetActive(resultPanel, state == GameState.Result);
        SetActive(codexPanel, false);
        SetActive(settingsPanel, false);
        if (state == GameState.Countdown) lastBeep = -1;
        if (state == GameState.Playing && countdownPanel != null && countdownPanel.activeSelf)
        {
            // 倒數結束：顯示「開始！」一下
            if (countdownText != null) { countdownText.text = "開始！"; countdownText.transform.localScale = Vector3.one; }
            goShownUntil = Time.time + 0.7f;
            Play(countdownGo);
        }
        else SetActive(countdownPanel, false);
        lastTick = -1;
        if (timerBox != null) { timerBox.color = timerNormalColor; timerBox.transform.localScale = Vector3.one; }
        UpdateTimer();
        RefreshScore();
        if (resultRoutine != null) { StopCoroutine(resultRoutine); resultRoutine = null; }
        if (state == GameState.Result) resultRoutine = StartCoroutine(ShowResult());
    }

    private void RefreshScore()
    {
        if (scoreText != null) scoreText.text = $"{game.Score} 分";
        if (lostItemsText != null) lostItemsText.text = game.LostItemsFound < game.LostItemsToPass
            ? $"遺失物 {game.LostItemsFound}/{game.LostItemsToPass}"
            : $"遺失物 {game.LostItemsFound} 件"; // 已達標就只顯示件數，避免「5/2」
    }

    private void ShowHowTo(bool show)
    {
        SetActive(howToPanel, show);
        SetActive(menuPanel, !show);
    }

    // 換頁：水波蓋滿時才真的切換。動畫期間暫停遊戲，不扣玩家時間；圖鑑開著就繼續暫停。
    private void Switch(bool forward, UnityAction change)
    {
        if (wipe == null)
        {
            change();
            PauseIfCovered();
            return;
        }
        if (wipe.IsPlaying) return;
        game.SetPaused(true);
        PlayWipe(forward, () => { change(); game.SetPaused(true); }, PauseIfCovered);
    }

    private void PlayWipe(bool forward, System.Action onCovered, System.Action onDone)
    {
        if (sfx != null && wipeSound != null) sfx.PlayOneShot(wipeSound, wipeVolume);
        wipe.Play(forward, onCovered, onDone);
    }

    private void PauseIfCovered() => game.SetPaused(codexPanel != null && codexPanel.activeSelf);

    // 時間到由 GameManager 觸發，也用水波帶到結算；其他狀態改變都發生在 Switch 蓋滿的時候。
    private void OnStateChanged()
    {
        if (game.State == GameState.Result && wipe != null && !wipe.IsPlaying)
        {
            UpdateTimer(); // 水漲上來前先歸零，不要停在 00:01
            PlayWipe(true, Refresh, null);
        }
        else Refresh();
    }

    private void ShowCodex(bool show)
    {
        SetActive(codexPanel, show);
        if (show) game.MarkDiscoveriesSeen();
    }

    // 設定是蓋在遊戲上的小面板，用滑入滑出，不用整頁的水波。
    private void ShowSettings(bool show)
    {
        if (settingsPanel == null) return;
        if (show)
        {
            settingsPanel.SetActive(true);
            game.SetPaused(true);
        }
        else UIMotion.Close(settingsPanel, PauseIfCovered); // 面板滑完才繼續計時
    }

    private static void QuitApp()
    {
#if UNITY_EDITOR
        UnityEditor.EditorApplication.isPlaying = false; // Editor 裡 Application.Quit 沒作用，改成停止 Play
#else
        Application.Quit();
#endif
    }

    // 結算：分數從 0 往上跳，過關的話再蓋上印章。
    private IEnumerator ShowResult()
    {
        if (resultTitleText != null) resultTitleText.text = game.Passed ? passMessage : failMessage;
        if (resultHintText != null) resultHintText.text = game.Passed ? passHint : failHint;
        if (resultItemsText != null)
            resultItemsText.text = $"遺失物 {game.LostItemsFound} 件・廢棄物 {game.Collected.Count - game.LostItemsFound} 件";
        float landed = ShowCollectedItems();
        if (ecoFactText != null) ecoFactText.text = PickEcoFact();
        if (resultStamp != null) resultStamp.gameObject.SetActive(false);

        float began = Time.unscaledTime, settled = Mathf.Max(landed, began + scoreCountUpTime);
        int finalScore = game.Score;
        // 版面留了三位數的寬度；破千時字縮小，「分」才不會被白鷺鷥的嘴擋住
        if (resultScoreText != null) resultScoreText.fontSize = scoreFontSize * 3 / Mathf.Max(3, finalScore.ToString().Length);
        for (float t = 0f; t < scoreCountUpTime && finalScore > 0; t += Time.deltaTime)
        {
            if (resultScoreText != null) resultScoreText.text = Mathf.RoundToInt(finalScore * (t / scoreCountUpTime)).ToString();
            TintResultWater(Mathf.InverseLerp(began, settled, Time.unscaledTime));
            yield return null;
        }
        if (resultScoreText != null) resultScoreText.text = finalScore.ToString();
        while (Time.unscaledTime < landed) // 貼紙都貼好才宣布結果
        {
            TintResultWater(Mathf.InverseLerp(began, settled, Time.unscaledTime));
            yield return null;
        }
        TintResultWater(1f);
        Play(game.Passed ? passSound : failSound);

        if (!game.Passed || resultStamp == null) yield break;
        resultStamp.gameObject.SetActive(true);
        const float stampTime = 0.25f;
        for (float t = 0f; t < stampTime; t += Time.deltaTime)
        {
            resultStamp.localScale = Vector3.one * Mathf.Lerp(2.5f, 1f, t / stampTime);
            yield return null;
        }
        resultStamp.localScale = Vector3.one;
        resultRoutine = null;
    }

    // 結算的水從混濁開始，隨著貼紙落下變清；撿得越多，最後越乾淨。
    private void TintResultWater(float k)
    {
        if (river == null) return;
        if (resultWaterColors == null) resultWaterColors = System.Array.ConvertAll(resultWater, g => g.color);
        for (int i = 0; i < resultWater.Length; i++)
        {
            resultWater[i].color = Color.Lerp(resultMudColor, resultWaterColors[i], river.CleanGoal * k);
        }
    }

    // 每種物品一張貼紙，右下角標數量，一張一張掉下來。種類少就放大，不要空一大塊。回傳最後一張落地的時間。
    private float ShowCollectedItems()
    {
        if (resultItemContainer == null || resultItemTemplate == null) return 0f;
        foreach (Transform child in resultItemContainer)
        {
            if (child.gameObject != resultItemTemplate) Destroy(child.gameObject);
        }

        var counts = new Dictionary<string, int>();
        var icons = new Dictionary<string, Sprite>();
        foreach (CollectedItem item in game.Collected)
        {
            counts.TryGetValue(item.Name, out int count);
            counts[item.Name] = count + 1;
            icons[item.Name] = item.Icon;
        }
        if (counts.Count == 0) return 0f;
        float scale = FitResultGrid(counts.Count), gap = Mathf.Min(0.18f, 1.5f / counts.Count), landed = 0f;
        int dropped = 0;
        foreach (KeyValuePair<string, int> pair in counts)
        {
            GameObject slot = Instantiate(resultItemTemplate, resultItemContainer);
            slot.SetActive(true);
            Image icon = slot.transform.Find("Icon").GetComponent<Image>();
            Text label = slot.transform.Find("Count").GetComponent<Text>();
            icon.sprite = icons[pair.Key];
            label.text = $"×{pair.Value}";
            label.fontSize = Mathf.RoundToInt(label.fontSize * Mathf.Min(scale, 1.4f));
            foreach (RectTransform part in new[] { icon.rectTransform, label.rectTransform })
            {
                part.sizeDelta *= scale;
                part.anchoredPosition *= scale;
            }
            StickerDrop drop = slot.GetComponent<StickerDrop>();
            if (drop != null) landed = drop.Drop(0.45f + dropped++ * gap, sfx, stickerSound); // 0.45 秒：等水波退掉
        }
        return landed;
    }

    // 選一個讓貼紙最大的欄數，格子寬度平均分配。回傳貼紙要放大幾倍。
    private float FitResultGrid(int kinds)
    {
        GridLayoutGroup grid = resultItemContainer.GetComponent<GridLayoutGroup>();
        Vector2 area = resultItemContainer.rect.size, cell = ((RectTransform)resultItemTemplate.transform).rect.size;
        const float maxScale = 1.9f;
        float best = 0f;
        for (int columns = 1; columns <= kinds; columns++)
        {
            int rows = Mathf.CeilToInt(kinds / (float)columns);
            float width = (area.x - grid.spacing.x * (columns - 1)) / columns;
            float height = (area.y - grid.spacing.y * (rows - 1)) / rows;
            float scale = Mathf.Min(maxScale, width / cell.x, height / cell.y);
            if (scale <= best) continue;
            best = scale;
            grid.constraint = GridLayoutGroup.Constraint.FixedColumnCount;
            grid.constraintCount = columns;
            grid.cellSize = new Vector2(width, cell.y * scale);
        }
        return best;
    }

    // 從這次撿到的東西挑一則小知識，其他的可以在圖鑑看。
    private string PickEcoFact()
    {
        if (game.Collected.Count == 0) return "戳破泡泡，就能認識筏子溪的環保小知識。";
        return game.Collected[Random.Range(0, game.Collected.Count)].EcoFact;
    }

    private static void SetActive(GameObject panel, bool active)
    {
        if (panel != null) panel.SetActive(active);
    }
}
