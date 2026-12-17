using System.Collections.Generic;
using System.Text;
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

    [Header("遊戲中")]
    [SerializeField] private Text timerText;
    [SerializeField] private Text scoreText;

    [Header("結算")]
    [SerializeField] private Text resultTitleText;
    [SerializeField] private Text resultScoreText;
    [SerializeField] private Text resultItemsText;
    [SerializeField] private Text ecoFactText;
    [SerializeField] private string passMessage = "過關！請向工作人員出示畫面蓋章";
    [SerializeField] private string failMessage = "差一點！再挑戰一次";

    [Header("首頁按鈕")]
    [SerializeField] private Button startButton;
    [SerializeField] private Button howToButton;
    [SerializeField] private Button menuQuitButton;
    [SerializeField] private Button howToBackButton;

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

    private void OnEnable()
    {
        if (game == null)
        {
            Debug.LogError($"{name}: GameUI 未指派 GameManager。", this);
            enabled = false;
            return;
        }
        game.StateChanged += Refresh;
        game.ScoreChanged += RefreshScore;

        Bind(startButton, game.Restart);
        Bind(howToButton, () => ShowHowTo(true));
        Bind(howToBackButton, () => ShowHowTo(false));
        Bind(menuQuitButton, QuitApp);
        Bind(gameBackButton, game.ReturnToMenu);
        Bind(settingsButton, () => ShowOverlay(settingsPanel, true));
        Bind(settingsResumeButton, () => ShowOverlay(settingsPanel, false));
        Bind(settingsMenuButton, game.ReturnToMenu);
        Bind(settingsQuitButton, QuitApp);
        Bind(codexButton, () => ShowOverlay(codexPanel, true));
        Bind(codexBackButton, () => ShowOverlay(codexPanel, false));
        Bind(resultRestartButton, game.Restart);
        Bind(resultMenuButton, game.ReturnToMenu);

        Refresh();
    }

    private void OnDisable()
    {
        if (game != null)
        {
            game.StateChanged -= Refresh;
            game.ScoreChanged -= RefreshScore;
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
        if (timerText != null && game.State == GameState.Playing)
        {
            int seconds = Mathf.CeilToInt(game.TimeLeft);
            timerText.text = $"{seconds / 60:00}:{seconds % 60:00}";
        }
        // 遊戲中圖卡離開畫面也顯示掃描提示
        bool showHint = game.State == GameState.WaitingForTarget || (game.State == GameState.Playing && !game.IsTargetVisible);
        if (scanHintPanel != null && scanHintPanel.activeSelf != showHint) scanHintPanel.SetActive(showHint);
    }

    private void Refresh()
    {
        GameState state = game.State;
        SetActive(menuPanel, state == GameState.Menu);
        SetActive(howToPanel, false);
        SetActive(hudPanel, state == GameState.WaitingForTarget || state == GameState.Playing);
        SetActive(resultPanel, state == GameState.Result);
        SetActive(codexPanel, false);
        SetActive(settingsPanel, false);
        if (state == GameState.WaitingForTarget && timerText != null) timerText.text = "00:00";
        RefreshScore();
        if (state == GameState.Result) FillResult();
    }

    private void RefreshScore()
    {
        if (scoreText != null) scoreText.text = $"分數 {game.Score}";
    }

    private void ShowHowTo(bool show)
    {
        SetActive(howToPanel, show);
        SetActive(menuPanel, !show);
    }

    // 設定和圖鑑蓋住畫面時暫停遊戲，關掉就繼續。
    private void ShowOverlay(GameObject panel, bool show)
    {
        SetActive(panel, show);
        game.SetPaused(show);
    }

    private static void QuitApp()
    {
#if UNITY_EDITOR
        UnityEditor.EditorApplication.isPlaying = false; // Editor 裡 Application.Quit 沒作用，改成停止 Play
#else
        Application.Quit();
#endif
    }

    private void FillResult()
    {
        if (resultTitleText != null) resultTitleText.text = game.Passed ? passMessage : failMessage;
        if (resultScoreText != null) resultScoreText.text = game.Score.ToString();
        if (resultItemsText != null)
            resultItemsText.text = $"找回遺失物 {game.LostItemsFound} 件\n{BuildItemList()}";
        if (ecoFactText != null) ecoFactText.text = BuildEcoFacts();
    }

    private string BuildItemList()
    {
        var cleared = new Dictionary<string, int>();
        var returned = new Dictionary<string, int>();
        foreach (CollectedItem item in game.Collected)
        {
            Dictionary<string, int> target = item.IsLostItem ? returned : cleared;
            target.TryGetValue(item.Name, out int count);
            target[item.Name] = count + 1;
        }

        var sb = new StringBuilder();
        sb.AppendLine("歸還遺失物：");
        AppendCounts(sb, returned);
        sb.AppendLine("清除廢棄物：");
        AppendCounts(sb, cleared);
        return sb.ToString();
    }

    private static void AppendCounts(StringBuilder sb, Dictionary<string, int> counts)
    {
        if (counts.Count == 0) sb.AppendLine("　（無）");
        foreach (KeyValuePair<string, int> pair in counts) sb.AppendLine($"　{pair.Key} ×{pair.Value}");
    }

    private string BuildEcoFacts()
    {
        var seen = new HashSet<string>();
        var sb = new StringBuilder();
        foreach (CollectedItem item in game.Collected)
        {
            if (!string.IsNullOrEmpty(item.EcoFact) && seen.Add(item.EcoFact)) sb.AppendLine($"・{item.EcoFact}");
        }
        return sb.Length > 0 ? sb.ToString() : "戳破泡泡就能認識筏子溪的環保小知識喔！";
    }

    private static void SetActive(GameObject panel, bool active)
    {
        if (panel != null) panel.SetActive(active);
    }
}
