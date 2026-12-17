using UnityEngine;

/// <summary>
/// 把這個 RectTransform 縮到手機的安全區域內，避開瀏海、圓角和底部手勢列。
/// 掛在 Canvas 底下一個全螢幕的空物件上，所有畫面放在它底下。
/// </summary>
[RequireComponent(typeof(RectTransform))]
public class SafeArea : MonoBehaviour
{
    private Rect applied;
    private Vector2Int screenSize;

    private void OnEnable() => Apply();

    private void Update()
    {
        if (Screen.safeArea != applied || Screen.width != screenSize.x || Screen.height != screenSize.y) Apply();
    }

    private void Apply()
    {
        applied = Screen.safeArea;
        screenSize = new Vector2Int(Screen.width, Screen.height);
        if (Screen.width <= 0 || Screen.height <= 0) return;
        var rt = (RectTransform)transform;
        rt.anchorMin = new Vector2(applied.xMin / Screen.width, applied.yMin / Screen.height);
        rt.anchorMax = new Vector2(applied.xMax / Screen.width, applied.yMax / Screen.height);
        rt.offsetMin = rt.offsetMax = Vector2.zero;
    }
}
