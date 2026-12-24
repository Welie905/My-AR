using UnityEngine;

/// <summary>
/// 把一組「照原圖座標擺好的零件」等比例縮放到剛好放進上一層，效果和 Image 的 Preserve Aspect 一樣。
/// 掛在零件的共同父物件上，這個物件的寬高就是原圖尺寸。
/// </summary>
[ExecuteAlways]
[RequireComponent(typeof(RectTransform))]
public class UIArtFit : MonoBehaviour
{
    private Vector2 fitted;

    private void OnEnable()
    {
        fitted = Vector2.zero;
        Canvas.willRenderCanvases += Fit; // 畫面要畫之前才量，轉向或改解析度時不會閃一格
        Fit();
    }

    private void OnDisable() => Canvas.willRenderCanvases -= Fit;

    private void Fit()
    {
        RectTransform rt = (RectTransform)transform;
        RectTransform frame = rt.parent as RectTransform;
        if (frame == null || frame.rect.size == fitted || rt.rect.width <= 0f || rt.rect.height <= 0f) return;
        fitted = frame.rect.size;
        rt.anchorMin = rt.anchorMax = rt.pivot = frame.pivot;
        rt.anchoredPosition = Vector2.zero;
        float s = Mathf.Min(fitted.x / rt.rect.width, fitted.y / rt.rect.height);
        rt.localScale = new Vector3(s, s, 1f);
    }
}
