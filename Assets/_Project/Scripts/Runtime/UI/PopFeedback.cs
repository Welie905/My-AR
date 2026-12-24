using System.Collections;
using UnityEngine;
using UnityEngine.UI;

/// <summary>
/// 泡泡被戳破時，在畫面上的泡泡位置飄出「+10」，往上飄並淡出。遺失物用另一個顏色。
/// 掛在 Screen Space - Overlay 的 Canvas 上。
/// </summary>
public class PopFeedback : MonoBehaviour
{
    [SerializeField] private Camera arCamera;           // 留空 = Camera.main
    [SerializeField] private Text template;             // 停用的 Text 範本（建議加 Outline）
    [SerializeField] private Color normalColor = Color.white;
    [SerializeField] private Color lostItemColor = new Color(1f, 0.78f, 0.24f);
    [SerializeField] private float riseDistance = 160f; // Canvas 單位
    [SerializeField] private float duration = 0.8f;

    private const float PopScale = 1.15f; // 剛跳出來時最大的樣子

    private RectTransform canvasRect;

    private void OnEnable()
    {
        canvasRect = (RectTransform)transform;
        Bubble.Popped += OnPopped;
    }

    private void OnDisable()
    {
        Bubble.Popped -= OnPopped;
    }

    private void OnPopped(Bubble bubble)
    {
        Camera cam = arCamera != null ? arCamera : Camera.main;
        if (cam == null || template == null) return;
        Vector3 screen = cam.WorldToScreenPoint(bubble.transform.position);
        if (screen.z < 0f) return; // 在相機後面
        RectTransformUtility.ScreenPointToLocalPointInRectangle(canvasRect, screen, null, out Vector2 local);

        Text label = Instantiate(template, canvasRect);
        label.gameObject.SetActive(true);
        label.text = bubble.IsLostItem ? $"+{bubble.ScoreValue} 找到了！" : $"+{bubble.ScoreValue}";
        label.color = bubble.IsLostItem ? lostItemColor : normalColor;
        float time = duration;
        if (!string.IsNullOrEmpty(bubble.PopMessage))
        {
            label.text = $"+{bubble.ScoreValue}\n{bubble.PopMessage}";
            label.verticalOverflow = VerticalWrapMode.Overflow; // 範本框只放得下一行「+50」，不放寬的話第二行會被切掉或折行
            label.horizontalOverflow = HorizontalWrapMode.Overflow;
            time *= 2.5f; // 字比較多，留久一點才看得完
        }
        // 泡泡靠邊時把字往內推，不要被螢幕切掉
        float room = Mathf.Max(0f, (canvasRect.rect.width - label.preferredWidth * PopScale) * 0.5f - 30f);
        local.x = Mathf.Clamp(local.x, -room, room);
        StartCoroutine(Rise((RectTransform)label.transform, label, local, time));
    }

    private IEnumerator Rise(RectTransform rt, Text label, Vector2 start, float time)
    {
        Color baseColor = label.color;
        for (float t = 0f; t < time; t += Time.deltaTime)
        {
            float k = t / time;
            rt.anchoredPosition = start + Vector2.up * (riseDistance * (1f - (1f - k) * (1f - k)));
            rt.localScale = Vector3.one * (k < 0.15f ? Mathf.Lerp(0.6f, PopScale, k / 0.15f) : Mathf.Lerp(PopScale, 1f, (k - 0.15f) / 0.85f));
            baseColor.a = k < 0.6f ? 1f : 1f - (k - 0.6f) / 0.4f;
            label.color = baseColor;
            yield return null;
        }
        Destroy(rt.gameObject);
    }
}
