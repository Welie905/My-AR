using UnityEngine;

/// <summary>
/// 介面小動畫：打開時從下方滑入（enterOffset），之後可以持續輕輕漂浮、搖擺。
/// 用在首頁插畫（草、泡泡、白鷺鷥）和底部滑出的面板。數值設 0 就是不動。
/// </summary>
public class UIMotion : MonoBehaviour
{
    [SerializeField] private float enterOffset;          // 從下方多遠滑進來（Canvas 單位）
    [SerializeField] private float enterTime = 0.35f;
    [SerializeField] private Vector2 floatDistance;      // 漂浮幅度
    [SerializeField] private float swayDegrees;          // 搖擺角度
    [SerializeField] private float period = 4f;          // 一次來回的秒數
    [SerializeField] private float phase;                // 錯開各物件的節奏

    private RectTransform rt;
    private Vector2 home;
    private float homeAngle;
    private float openedAt;

    private void Awake()
    {
        rt = (RectTransform)transform;
        home = rt.anchoredPosition;
        homeAngle = rt.localEulerAngles.z;
    }

    private void OnEnable()
    {
        openedAt = Time.unscaledTime;
        Apply();
    }

    private void OnDisable()
    {
        rt.anchoredPosition = home;
        rt.localEulerAngles = new Vector3(0f, 0f, homeAngle);
    }

    private void Update() => Apply();

    private void Apply()
    {
        float left = 1f - Mathf.Clamp01((Time.unscaledTime - openedAt) / Mathf.Max(0.01f, enterTime));
        float wave = Mathf.Sin((Time.unscaledTime / Mathf.Max(0.1f, period) + phase) * Mathf.PI * 2f);
        rt.anchoredPosition = home + floatDistance * wave + Vector2.down * (enterOffset * left * left * left);
        rt.localEulerAngles = new Vector3(0f, 0f, homeAngle + swayDegrees * wave);
    }
}
