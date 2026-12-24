using UnityEngine;
using UnityEngine.UI;

/// <summary>
/// 白鷺鷥的脖子：長度固定、只會彎曲的一條白色帶子，形狀由 9 個方向角決定（由 EgretRig 每格更新）。
/// 座標和 Tools/make_ui_art.py 的 egret() 相同；這個物件的 pivot 要在左上角。
/// </summary>
[RequireComponent(typeof(CanvasRenderer))]
public class EgretNeck : MaskableGraphic
{
    private const int Segments = 32;
    private const int CapSteps = 10;
    private const float Length = 600f;
    private const float Feather = 2.5f; // 邊緣淡出，避免鋸齒
    private static readonly Vector2 Base = new Vector2(396f, -650f);

    private readonly Vector2[] points = new Vector2[Segments + 1];
    private float[] angles = { -161f, -145f, -121f, -82f, -49f, -45f, -71f, -117f, -162f };

    /// <summary>依方向角（度，順時針為正）重算脖子，回傳頭要接的位置。</summary>
    public Vector2 Bend(float[] newAngles)
    {
        angles = newAngles;
        Trace();
        SetVerticesDirty();
        return points[Segments];
    }

    private void Trace()
    {
        points[0] = Base;
        for (int i = 0; i < Segments; i++)
        {
            float u = (i + 0.5f) / Segments * (angles.Length - 1);
            int k = Mathf.Min((int)u, angles.Length - 2);
            float a = Mathf.Lerp(angles[k], angles[k + 1], u - k) * Mathf.Deg2Rad;
            points[i + 1] = points[i] + new Vector2(Mathf.Cos(a), -Mathf.Sin(a)) * (Length / Segments);
        }
    }

    private static float HalfWidth(float t)
    {
        if (t < 0.18f) return Mathf.Lerp(56f, 38f, t / 0.18f);
        return t < 0.45f ? Mathf.Lerp(38f, 28f, (t - 0.18f) / 0.27f) : Mathf.Lerp(28f, 22f, (t - 0.45f) / 0.55f);
    }

    protected override void OnPopulateMesh(VertexHelper vh)
    {
        vh.Clear();
        Trace();
        Color32 solid = color, clear = new Color(color.r, color.g, color.b, 0f);
        for (int i = 0; i <= Segments; i++)
        {
            Vector2 along = (points[Mathf.Min(i + 1, Segments)] - points[Mathf.Max(i - 1, 0)]).normalized;
            Vector2 side = new Vector2(-along.y, along.x);
            float w = HalfWidth(i / (float)Segments);
            vh.AddVert(points[i] + side * (w + Feather), clear, Vector2.zero);
            vh.AddVert(points[i] + side * w, solid, Vector2.zero);
            vh.AddVert(points[i] - side * w, solid, Vector2.zero);
            vh.AddVert(points[i] - side * (w + Feather), clear, Vector2.zero);
            if (i == 0) continue;
            for (int k = 0; k < 3; k++)
            {
                int a = (i - 1) * 4 + k, b = i * 4 + k;
                vh.AddTriangle(a, b, b + 1);
                vh.AddTriangle(b + 1, a + 1, a);
            }
        }

        // 末端圓頭，頭轉動時脖子不會露出缺口
        Vector2 tip = points[Segments];
        float r = HalfWidth(1f);
        int center = vh.currentVertCount;
        vh.AddVert(tip, solid, Vector2.zero);
        for (int i = 0; i <= CapSteps * 2; i++)
        {
            float a = i / (float)CapSteps * Mathf.PI;
            Vector2 dir = new Vector2(Mathf.Cos(a), Mathf.Sin(a));
            vh.AddVert(tip + dir * r, solid, Vector2.zero);
            vh.AddVert(tip + dir * (r + Feather), clear, Vector2.zero);
            if (i == 0) continue;
            int n = center + 1 + i * 2;
            vh.AddTriangle(center, n - 2, n);
            vh.AddTriangle(n - 2, n - 1, n + 1);
            vh.AddTriangle(n + 1, n, n - 2);
        }
    }
}
