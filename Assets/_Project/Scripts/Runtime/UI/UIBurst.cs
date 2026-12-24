using UnityEngine;
using UnityEngine.UI;

/// <summary>小圓點往四面八方噴出再落下：泡泡破掉、水花、圖鑑翻開時用。圓點就是子物件，平常看不見。</summary>
public class UIBurst : MonoBehaviour
{
    [SerializeField] private float distance = 130f;  // 噴多遠（Canvas 單位）
    [SerializeField] private float drop = 90f;       // 結束時往下掉多少
    [SerializeField] private float time = 0.55f;
    [SerializeField, Range(0f, 360f)] private float spread = 360f; // 噴的角度範圍，以正上方為中心

    private Graphic[] dots;
    private Vector2[] targets;
    private float startedAt = -100f;

    private void Awake()
    {
        dots = GetComponentsInChildren<Graphic>(true);
        targets = new Vector2[dots.Length];
    }

    private void OnEnable() => Hide();

    public void Play()
    {
        startedAt = Time.unscaledTime;
        for (int i = 0; i < dots.Length; i++)
        {
            float a = (90f - spread * 0.5f + spread * (i + Random.Range(0.1f, 0.9f)) / dots.Length) * Mathf.Deg2Rad;
            targets[i] = new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * (distance * Random.Range(0.65f, 1.1f));
        }
        Update();
    }

    private void Hide()
    {
        startedAt = -100f;
        foreach (Graphic dot in dots) dot.canvasRenderer.SetAlpha(0f);
    }

    private void Update()
    {
        if (startedAt < 0f) return;
        float k = (Time.unscaledTime - startedAt) / time;
        if (k >= 1f)
        {
            Hide();
            return;
        }
        float move = 1f - (1f - k) * (1f - k);
        for (int i = 0; i < dots.Length; i++)
        {
            dots[i].rectTransform.anchoredPosition = targets[i] * move + Vector2.down * (drop * k * k);
            dots[i].rectTransform.localScale = Vector3.one * (1f - k * 0.7f);
            dots[i].canvasRenderer.SetAlpha(Mathf.Clamp01((1f - k) * 2.5f));
        }
    }
}
