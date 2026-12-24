using System;
using UnityEngine;
using UnityEngine.UI;

/// <summary>
/// 介面小動畫：打開時從下方滑入（enterOffset），之後可以持續輕輕漂浮、搖擺。
/// 用在首頁插畫（標題字、泡泡、太陽）和底部滑出的面板。數值設 0 就是不動。
/// 底部面板要關閉時呼叫 UIMotion.Close(面板)，會滑回下方再停用。
/// </summary>
public class UIMotion : MonoBehaviour
{
    [SerializeField] private float enterOffset;          // 從下方多遠滑進來（Canvas 單位）
    [SerializeField] private float enterTime = 0.35f;
    [SerializeField] private Graphic backdrop;           // 面板後面的半透明底，跟著淡入淡出（可留空）
    [SerializeField] private Vector2 floatDistance;      // 漂浮幅度
    [SerializeField] private float swayDegrees;          // 搖擺角度
    [SerializeField] private Vector2 pulse;              // 大小變化的比例，x、y 正負相反就像泡泡被捏
    [SerializeField] private float period = 4f;          // 一次來回的秒數
    [SerializeField] private float phase;                // 錯開各物件的節奏

    private RectTransform rt;
    private Vector2 home;
    private float homeAngle;
    private Vector3 homeScale;
    private float openedAt;
    private float closingAt = -1f;
    private GameObject closingPanel;
    private Action onClosed;

    private void Awake()
    {
        rt = (RectTransform)transform;
        home = rt.anchoredPosition;
        homeAngle = rt.localEulerAngles.z;
        homeScale = rt.localScale;
    }

    private void OnEnable()
    {
        openedAt = Time.unscaledTime;
        Apply();
    }

    /// <summary>讓面板裡的 UIMotion 滑出畫面後停用面板，再執行 onClosed；沒有 UIMotion 就直接停用。</summary>
    public static void Close(GameObject panel, Action onClosed = null)
    {
        UIMotion motion = panel.GetComponentInChildren<UIMotion>();
        if (motion == null)
        {
            panel.SetActive(false);
            onClosed?.Invoke();
        }
        else if (motion.closingAt < 0f)
        {
            motion.closingAt = Time.unscaledTime;
            motion.closingPanel = panel;
            motion.onClosed = onClosed;
        }
    }

    private void OnDisable()
    {
        closingAt = -1f;
        rt.anchoredPosition = home;
        rt.localEulerAngles = new Vector3(0f, 0f, homeAngle);
        rt.localScale = homeScale;
    }

    private void Update()
    {
        Apply();
        if (closingAt < 0f || Time.unscaledTime - closingAt < enterTime) return;
        closingPanel.SetActive(false); // OnDisable 會把 closingAt 還原
        onClosed?.Invoke();
    }

    private void Apply()
    {
        float left = 1f - Mathf.Clamp01((Time.unscaledTime - openedAt) / Mathf.Max(0.01f, enterTime));
        float away = left * left * left; // 0 = 就定位，1 = 在畫面下方
        if (closingAt >= 0f)
        {
            float k = Mathf.Clamp01((Time.unscaledTime - closingAt) / Mathf.Max(0.01f, enterTime));
            away = k * k;
        }
        if (backdrop != null) backdrop.canvasRenderer.SetAlpha(1f - away);
        float wave = Mathf.Sin((Time.unscaledTime / Mathf.Max(0.1f, period) + phase) * Mathf.PI * 2f);
        rt.anchoredPosition = home + floatDistance * wave + Vector2.down * (enterOffset * away);
        rt.localEulerAngles = new Vector3(0f, 0f, homeAngle + swayDegrees * wave);
        if (pulse == Vector2.zero) return;
        float squeeze = Mathf.Sin((Time.unscaledTime / Mathf.Max(0.1f, period) * 1.7f + phase) * Mathf.PI * 2f);
        rt.localScale = Vector3.Scale(homeScale, new Vector3(1f + pulse.x * squeeze, 1f + pulse.y * squeeze, 1f));
    }
}
