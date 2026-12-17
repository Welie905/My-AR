using System.Collections.Generic;
using System.Text;
using UnityEngine;
using UnityEngine.UI;

/// <summary>
/// 依 GameManager 狀態切換畫面：掃描提示、遊戲中 HUD、結算面板，以及 BAG 收集清單。
/// 文字使用 uGUI Text（Legacy），中文可直接顯示，不需另做 TMP 中文字型。
/// </summary>
public class GameUI : MonoBehaviour
{
    [SerializeField] private GameManager game;

    [Header("面板")]
    [SerializeField] private GameObject scanHintPanel;
    [SerializeField] private GameObject hudPanel;
    [SerializeField] private GameObject resultPanel;
    [SerializeField] private GameObject bagPanel;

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

    [Header("背包")]
    [SerializeField] private Text bagItemsText;

    [Header("按鈕")]
    [SerializeField] private Button bagButton;
    [SerializeField] private Button backButton;
    [SerializeField] private Button restartButton;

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
        if (bagButton != null) bagButton.onClick.AddListener(ToggleBag);
        if (backButton != null) backButton.onClick.AddListener(OnBack);
        if (restartButton != null) restartButton.onClick.AddListener(game.Restart);
        Refresh();
    }

    private void OnDisable()
    {
        if (game == null) return;
        game.StateChanged -= Refresh;
        game.ScoreChanged -= RefreshScore;
        if (bagButton != null) bagButton.onClick.RemoveListener(ToggleBag);
        if (backButton != null) backButton.onClick.RemoveListener(OnBack);
        if (restartButton != null) restartButton.onClick.RemoveListener(game.Restart);
    }

    private void Update()
    {
        if (timerText != null && game.State == GameState.Playing)
            timerText.text = Mathf.CeilToInt(game.TimeLeft).ToString();
    }

    private void Refresh()
    {
        GameState state = game.State;
        SetActive(scanHintPanel, state == GameState.WaitingForTarget);
        SetActive(hudPanel, state == GameState.Playing);
        SetActive(resultPanel, state == GameState.Result);
        SetActive(bagPanel, false);
        RefreshScore();
        if (state == GameState.Result) FillResult();
    }

    private void RefreshScore()
    {
        if (scoreText != null) scoreText.text = $"分數 {game.Score}";
        if (bagPanel != null && bagPanel.activeSelf) FillBag();
    }

    private void FillResult()
    {
        if (resultTitleText != null) resultTitleText.text = game.Passed ? passMessage : failMessage;
        if (resultScoreText != null)
            resultScoreText.text = $"總分 {game.Score}　找回遺失物 {game.LostItemsFound} 件";
        if (resultItemsText != null) resultItemsText.text = BuildItemList();
        if (ecoFactText != null) ecoFactText.text = BuildEcoFacts();
    }

    private void ToggleBag()
    {
        if (bagPanel == null) return;
        bagPanel.SetActive(!bagPanel.activeSelf);
        if (bagPanel.activeSelf) FillBag();
    }

    // BACK：背包開著就關背包，否則回到掃描畫面重新開始。
    private void OnBack()
    {
        if (bagPanel != null && bagPanel.activeSelf) bagPanel.SetActive(false);
        else game.Restart();
    }

    private void FillBag()
    {
        if (bagItemsText != null) bagItemsText.text = BuildItemList();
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
