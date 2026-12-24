using System;
using System.Collections.Generic;
using UnityEngine;

public enum GameState { Menu, WaitingForTarget, Countdown, Playing, Result }

public readonly struct CollectedItem
{
    public readonly string Name;
    public readonly bool IsLostItem;
    public readonly int Score;
    public readonly string EcoFact;
    public readonly Sprite Icon;

    public CollectedItem(string name, bool isLostItem, int score, string ecoFact, Sprite icon = null)
    {
        Name = name;
        IsLostItem = isLostItem;
        Score = score;
        EcoFact = ecoFact;
        Icon = icon;
    }
}

/// <summary>
/// 管遊戲流程：主選單 → 等待掃圖卡 → 3、2、1 倒數 → 60 秒遊戲 → 結算與過關判定；並記錄本次開啟 App 後收集過的物品（圖鑑）。
/// 圖卡事件從 Vuforia ImageTarget 的 DefaultObserverEventHandler 在 Inspector 接進來：
/// On Target Found → OnTargetFound()，On Target Lost → OnTargetLost()。
/// </summary>
public class GameManager : MonoBehaviour
{
    public static GameManager Instance { get; private set; }

    [SerializeField] private float gameDuration = 60f;
    [SerializeField] private float countdownDuration = 3f;  // 掃到圖卡後的「3、2、1」秒數；0 = 直接開始
    [SerializeField] private int lostItemsToPass = 2;
    [SerializeField] private int scoreToPass = 100;
    [SerializeField] private BubbleSpawner spawner;

    public GameState State { get; private set; } = GameState.Menu;
    public int Score { get; private set; }
    public int LostItemsFound { get; private set; }
    public int LostItemsToPass => lostItemsToPass;
    public float TimeLeft { get; private set; }
    public bool IsTargetVisible { get; private set; }
    public bool Passed { get; private set; }
    public bool IsPaused { get; private set; }
    public float CountdownLeft { get; private set; }
    /// <summary>圖鑑有新解鎖、玩家還沒打開圖鑑看過。</summary>
    public bool HasUnseenDiscovery { get; private set; }
    public IReadOnlyList<CollectedItem> Collected => collected;
    public bool IsRunning => State == GameState.Playing && IsTargetVisible && !IsPaused;

    public event Action StateChanged;
    public event Action ScoreChanged;
    /// <summary>某種物品第一次被收集（圖鑑新解鎖），參數是物品名稱。</summary>
    public event Action<string> Discovered;

    private readonly List<CollectedItem> collected = new List<CollectedItem>();
    // 圖鑑：物品名稱 → 本次開啟 App 後累計收集數。shortcut: 不存檔，關掉 App 就清空；要跨次保留再改用 PlayerPrefs。
    private readonly Dictionary<string, int> discovered = new Dictionary<string, int>();

    public int DiscoveredCount(string itemName) => discovered.TryGetValue(itemName, out int n) ? n : 0;

    /// <summary>過關條件：找回足夠遺失物，或分數達標。</summary>
    public static bool IsPassed(int score, int lostItemsFound, int scoreToPass, int lostItemsToPass)
    {
        return lostItemsFound >= lostItemsToPass || score >= scoreToPass;
    }

    private void Awake()
    {
        if (Instance != null && Instance != this)
        {
            Debug.LogWarning("場景中有兩個 GameManager，移除多的那個。", this);
            Destroy(this);
            return;
        }
        Instance = this;
        Application.targetFrameRate = 60; // 手機不設定的話 Unity 只跑 30
    }

    private void OnDestroy()
    {
        if (Instance == this) Instance = null;
    }

    private void Update()
    {
        if (State == GameState.Countdown && IsTargetVisible && !IsPaused)
        {
            CountdownLeft -= Time.deltaTime;
            if (CountdownLeft <= 0f) BeginPlaying();
            return;
        }
        if (!IsRunning) return;
        TimeLeft = Mathf.Max(0f, TimeLeft - Time.deltaTime);
        if (TimeLeft <= 0f) EndGame();
    }

    public void OnTargetFound()
    {
        IsTargetVisible = true;
        if (State == GameState.WaitingForTarget) StartGame();
    }

    // 圖卡離開畫面時倒數暫停，不扣玩家時間。
    public void OnTargetLost()
    {
        IsTargetVisible = false;
    }

    /// <summary>泡泡被戳破時呼叫。不在遊戲中回傳 false，泡泡就不會消失。</summary>
    public bool Collect(CollectedItem item)
    {
        if (!IsRunning) return false;
        collected.Add(item);
        bool isNew = DiscoveredCount(item.Name) == 0;
        discovered[item.Name] = DiscoveredCount(item.Name) + 1;
        if (isNew)
        {
            HasUnseenDiscovery = true;
            Discovered?.Invoke(item.Name);
        }
        Score += item.Score;
        if (item.IsLostItem) LostItemsFound++;
        ScoreChanged?.Invoke();
        return true;
    }

    /// <summary>開始／重玩：回到等待掃描；圖卡還在畫面中就直接開始。</summary>
    public void Restart()
    {
        if (spawner != null) spawner.Clear();
        IsPaused = false;
        collected.Clear();
        Score = 0;
        LostItemsFound = 0;
        Passed = false;
        TimeLeft = gameDuration;
        SetState(GameState.WaitingForTarget);
        if (IsTargetVisible) StartGame();
    }

    public void ReturnToMenu()
    {
        if (spawner != null) spawner.Clear();
        IsPaused = false;
        SetState(GameState.Menu);
    }

    public void MarkDiscoveriesSeen()
    {
        HasUnseenDiscovery = false;
    }

    /// <summary>開設定或圖鑑時暫停：倒數、生泡泡、戳泡泡都停下來。</summary>
    public void SetPaused(bool paused)
    {
        IsPaused = paused;
    }

    private void StartGame()
    {
        CountdownLeft = countdownDuration;
        if (countdownDuration > 0f) SetState(GameState.Countdown);
        else BeginPlaying();
    }

    private void BeginPlaying()
    {
        CountdownLeft = 0f;
        SetState(GameState.Playing);
    }

    private void EndGame()
    {
        if (spawner != null) spawner.Clear();
        Passed = IsPassed(Score, LostItemsFound, scoreToPass, lostItemsToPass);
        SetState(GameState.Result);
    }

    private void SetState(GameState state)
    {
        State = state;
        StateChanged?.Invoke();
    }
}
