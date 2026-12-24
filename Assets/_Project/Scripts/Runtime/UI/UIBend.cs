using UnityEngine;
using UnityEngine.UI;

/// <summary>讓圖片像草一樣被風吹彎：底部固定，越上面彎越多，晚一點才跟上。掛在 Image（Simple）上。</summary>
public class UIBend : BaseMeshEffect
{
    private const int Rows = 14;

    [SerializeField] private float amount = 0.05f;   // 頂端左右擺幅，佔圖片高度的比例
    [SerializeField] private float lean = 0.02f;     // 風一直往右吹的程度
    [SerializeField] private float period = 3.6f;
    [SerializeField] private float phase;
    [SerializeField] private float lag = 0.16f;      // 頂端比底部慢幾個週期

    private void Update()
    {
        if (graphic != null) graphic.SetVerticesDirty();
    }

    public override void ModifyMesh(VertexHelper vh)
    {
        if (!IsActive() || !Application.isPlaying || vh.currentVertCount != 4) return;
        UIVertex bl = default, tl = default, tr = default, br = default;
        vh.PopulateUIVertex(ref bl, 0);
        vh.PopulateUIVertex(ref tl, 1);
        vh.PopulateUIVertex(ref tr, 2);
        vh.PopulateUIVertex(ref br, 3);
        vh.Clear();

        float height = tl.position.y - bl.position.y;
        float t = Time.unscaledTime;
        float gust = 0.65f + 0.35f * Mathf.Sin(t * 0.55f - phase); // 陣風：一下大一下小
        for (int i = 0; i <= Rows; i++)
        {
            float h = i / (float)Rows;
            float wave = Mathf.Sin((t / Mathf.Max(0.1f, period) - phase - h * lag) * Mathf.PI * 2f);
            float dx = (lean + amount * wave) * gust * h * h * height;
            Vector3 shift = new Vector3(dx, -dx * dx / Mathf.Max(1f, height), 0f);
            vh.AddVert(Mix(bl, tl, h, shift));
            vh.AddVert(Mix(br, tr, h, shift));
            if (i == 0) continue;
            int k = i * 2;
            vh.AddTriangle(k - 2, k, k + 1);
            vh.AddTriangle(k + 1, k - 1, k - 2);
        }
    }

    private static UIVertex Mix(UIVertex a, UIVertex b, float h, Vector3 shift)
    {
        a.position = Vector3.Lerp(a.position, b.position, h) + shift;
        a.uv0 = Vector4.Lerp(a.uv0, b.uv0, h);
        return a;
    }
}
