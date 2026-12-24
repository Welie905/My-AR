using System;
using System.Collections;
using UnityEngine;

/// <summary>
/// 換頁動畫：溪水漲過整個畫面，蓋滿時換頁，再繼續流出畫面。往前走水往上漲，返回時水往下退。
/// 掛在 GameCanvas/Wipe（保持啟用）；播放時 cover 會擋住所有點擊。
/// </summary>
public class ScreenWipe : MonoBehaviour
{
    [SerializeField] private GameObject cover;          // 平常停用：全螢幕擋點擊的透明圖，底下放 water
    [SerializeField] private RectTransform water;       // 比畫面高一點的水，上下都有波浪邊
    [SerializeField] private RectTransform[] waves;     // 波浪邊，流動時左右漂
    [SerializeField] private RectTransform[] bubbles;   // 跟著水走，但比水快一點
    [SerializeField] private float coverTime = 0.36f;
    [SerializeField] private float holdTime = 0.03f;
    [SerializeField] private float revealTime = 0.4f;
    [SerializeField] private float overshoot = 240f;    // 水超出畫面上下緣的高度（含波浪）

    private Vector2[] waveHome;
    private Vector2[] bubbleHome;

    public bool IsPlaying { get; private set; }

    private void Awake()
    {
        waveHome = Array.ConvertAll(waves, w => w.anchoredPosition);
        bubbleHome = Array.ConvertAll(bubbles, b => b.anchoredPosition);
        cover.SetActive(false);
    }

    private void OnDisable()
    {
        IsPlaying = false;
        cover.SetActive(false);
    }

    /// <summary>onCovered 在畫面完全被蓋住時執行（在這裡換頁），onDone 在水退完後執行。</summary>
    public void Play(bool forward, Action onCovered, Action onDone)
    {
        StartCoroutine(Run(forward ? 1f : -1f, onCovered, onDone));
    }

    private IEnumerator Run(float direction, Action onCovered, Action onDone)
    {
        IsPlaying = true;
        transform.SetAsLastSibling(); // 飄字是動態加在 Canvas 最後面的，要蓋過它
        cover.SetActive(true);
        for (float t = 0f; t < coverTime; t += Step())
        {
            float left = 1f - t / coverTime;
            Place(-direction * left * left);
            yield return null;
        }
        Place(0f);
        yield return null; // 先畫出蓋滿的一格，再換頁
        onCovered?.Invoke();
        for (float t = 0f; t < holdTime; t += Step()) yield return null;
        for (float t = 0f; t < revealTime; t += Step())
        {
            float k = t / revealTime;
            Place(direction * k * k);
            yield return null;
        }
        cover.SetActive(false);
        IsPlaying = false;
        onDone?.Invoke();
    }

    // 換頁那一格可能比較久，限制步長，動畫才不會跳過去。
    private static float Step() => Mathf.Min(Time.unscaledDeltaTime, 1f / 30f);

    // position：-1 在畫面下方，0 蓋滿，1 在畫面上方。
    private void Place(float position)
    {
        float distance = ((RectTransform)transform).rect.height + overshoot;
        water.anchoredPosition = new Vector2(0f, position * distance);
        for (int i = 0; i < waves.Length; i++)
            waves[i].anchoredPosition = waveHome[i] + Vector2.right * (position * (i % 2 == 0 ? 160f : -160f));
        for (int i = 0; i < bubbles.Length; i++)
            bubbles[i].anchoredPosition = bubbleHome[i] + Vector2.up * (position * (180f + 90f * i));
    }
}
