using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

/// <summary>首頁的泡泡可以戳：破掉、裡面的東西掉下去，過一會再長出新的泡泡。讓玩家還沒開始就先學會「戳泡泡」。</summary>
public class HomeBubble : MonoBehaviour, IPointerDownHandler
{
    private const float PopTime = 0.09f, FallTime = 0.75f, GrowTime = 0.55f;

    [SerializeField] private Graphic fill;           // 泡泡底色，也是可以戳的範圍
    [SerializeField] private Graphic glass;
    [SerializeField] private Graphic item;
    [SerializeField] private UIBurst burst;
    [SerializeField] private AudioSource sfx;        // 可留空
    [SerializeField] private AudioClip popSound;
    [SerializeField] private float regrowAfter = 1.6f; // 戳破後幾秒長回來

    private UIMotion itemMotion;
    private float poppedAt = -1f;
    private bool burstPlayed;

    private void Awake() => itemMotion = item.GetComponent<UIMotion>();

    private void OnDisable() => Restore();

    public void OnPointerDown(PointerEventData e)
    {
        if (poppedAt >= 0f) return;
        poppedAt = Time.unscaledTime;
        burstPlayed = false;
        fill.raycastTarget = false;
        if (sfx != null && popSound != null) sfx.PlayOneShot(popSound);
    }

    private void Update()
    {
        if (poppedAt < 0f) return;
        float t = Time.unscaledTime - poppedAt;
        if (t < PopTime)
        {
            transform.localScale = Vector3.one * (1f + 0.15f * t / PopTime); // 先撐大一下
            return;
        }
        if (!burstPlayed)
        {
            burstPlayed = true;
            transform.localScale = Vector3.one;
            fill.canvasRenderer.SetAlpha(0f);
            glass.canvasRenderer.SetAlpha(0f);
            itemMotion.enabled = false; // 掉落時由這裡控制位置
            burst.Play();
        }
        float fall = t - PopTime;
        if (fall < FallTime)
        {
            item.rectTransform.anchoredPosition = new Vector2(30f * fall, 260f * fall - 1500f * fall * fall);
            item.rectTransform.localEulerAngles = new Vector3(0f, 0f, -170f * fall);
            item.canvasRenderer.SetAlpha(Mathf.Clamp01((FallTime - fall) / 0.2f));
            return;
        }
        float grow = (t - regrowAfter) / GrowTime;
        if (grow < 0f)
        {
            transform.localScale = Vector3.zero;
            return;
        }
        if (!itemMotion.enabled) ShowParts();
        if (grow >= 1f)
        {
            Restore();
            return;
        }
        float k = grow - 1f;
        transform.localScale = Vector3.one * (1f + 2.7f * k * k * k + 1.7f * k * k); // 長大時微微超過再縮回
    }

    private void ShowParts()
    {
        itemMotion.enabled = true; // UIMotion 停用時已把位置和角度還原
        item.rectTransform.anchoredPosition = Vector2.zero;
        fill.canvasRenderer.SetAlpha(1f);
        glass.canvasRenderer.SetAlpha(1f);
        item.canvasRenderer.SetAlpha(1f);
    }

    private void Restore()
    {
        if (poppedAt < 0f) return;
        poppedAt = -1f;
        ShowParts();
        fill.raycastTarget = true;
        transform.localScale = Vector3.one;
    }
}
