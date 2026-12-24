using UnityEngine;
using UnityEngine.UI;

/// <summary>水面漣漪：子物件的圈圈輪流從小變大再淡掉。strength 0 = 沒有漣漪，1 = 最明顯。</summary>
public class UIRipple : MonoBehaviour
{
    [SerializeField] private float period = 4f;
    [SerializeField, Range(0f, 1f)] private float strength = 1f;

    private Graphic[] rings;
    private float shown;
    private float clock;

    /// <summary>白鷺鷥把嘴伸進水裡時設 1，離開水面設 0。</summary>
    public float Strength { set => strength = value; }

    private void Awake() => rings = GetComponentsInChildren<Graphic>(true);

    private void OnEnable()
    {
        shown = strength;
        clock = 0f;
        Update();
    }

    private void Update()
    {
        if (shown <= 0f && strength > 0f) clock = 0f; // 重新出現時從小圈開始
        shown = Mathf.MoveTowards(shown, strength, Time.unscaledDeltaTime * 2.5f);
        clock += Time.unscaledDeltaTime / Mathf.Max(0.1f, period);
        for (int i = 0; i < rings.Length; i++)
        {
            float k = Mathf.Repeat(clock + i / (float)rings.Length, 1f);
            float size = Mathf.Lerp(0.12f, 1f, k);
            rings[i].rectTransform.localScale = new Vector3(size, size, 1f);
            rings[i].canvasRenderer.SetAlpha(shown * (1f - k) * Mathf.Clamp01(k * 8f));
        }
    }
}
