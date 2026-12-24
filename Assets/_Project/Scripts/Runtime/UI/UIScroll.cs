using UnityEngine;

/// <summary>
/// 橫向移動。loopWidth 大於 0：圖案每隔這麼寬重複一次（溪水），物件左邊要多留一個 loopWidth。
/// loopWidth 為 0：從畫面左邊外面開到右邊外面，休息 pause 秒再來一次（高鐵）；物件的錨點要在左邊、pivot x 為 0。
/// </summary>
public class UIScroll : MonoBehaviour
{
    [SerializeField] private float speed = 20f;      // 每秒幾個 Canvas 單位，負的往左
    [SerializeField] private float loopWidth;
    [SerializeField] private float pause = 6f;       // 只有 loopWidth 為 0 時使用
    [SerializeField] private float firstDelay = 1f;  // 打開畫面後多久第一次經過
    [SerializeField] private float bob;              // 上下起伏幅度
    [SerializeField] private float bobPeriod = 5f;

    private RectTransform rt;
    private Vector2 home;
    private float startedAt;

    private void Awake()
    {
        rt = (RectTransform)transform;
        home = rt.anchoredPosition;
    }

    private void OnEnable()
    {
        startedAt = Time.unscaledTime;
        Update();
    }

    private void OnDisable() => rt.anchoredPosition = home;

    private void Update()
    {
        float t = Time.unscaledTime, x;
        if (loopWidth > 0f)
        {
            x = home.x + Mathf.Repeat(t * speed, loopWidth);
        }
        else
        {
            float width = rt.rect.width, trip = ((RectTransform)rt.parent).rect.width + width;
            float time = trip / Mathf.Max(1f, Mathf.Abs(speed)), since = t - startedAt - firstDelay;
            float k = since < 0f ? 0f : Mathf.Clamp01(Mathf.Repeat(since, time + pause) / time);
            x = -width + trip * (speed < 0f ? 1f - k : k);
        }
        rt.anchoredPosition = new Vector2(x, home.y + bob * Mathf.Sin(t / Mathf.Max(0.1f, bobPeriod) * Mathf.PI * 2f));
    }
}
