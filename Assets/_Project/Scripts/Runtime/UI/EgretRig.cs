using UnityEngine;
using UnityEngine.EventSystems;

/// <summary>
/// 首頁的白鷺鷥：平常呼吸、眨眼、輕輕伸縮脖子，每隔幾秒低頭把嘴探進水裡；戳牠會嚇一跳，跳起來拍翅膀。
/// 腳不動；身體以腳的上端為軸傾斜，脖子（EgretNeck）只改變彎曲，頭接在脖子末端。
/// </summary>
public class EgretRig : MonoBehaviour, IPointerDownHandler
{
    [SerializeField] private RectTransform body;      // 身體＋脖子＋頭的共同父物件，pivot 在腳的上端
    [SerializeField] private EgretNeck neck;
    [SerializeField] private RectTransform head;      // pivot 在頭和脖子相接處
    [SerializeField] private RectTransform crest;     // 頭羽
    [SerializeField] private GameObject eyelid;
    [SerializeField] private UIRipple beakRipple;     // 嘴碰到水面時的漣漪
    [SerializeField] private float firstDip = 2.5f;   // 打開首頁後多久第一次低頭
    [SerializeField] private Vector2 dipEvery = new Vector2(6f, 10f); // 之後每隔幾秒（隨機）

    [Header("戳到時嚇一跳")]
    [SerializeField] private RectTransform wingNear;  // pivot 在肩膀
    [SerializeField] private RectTransform wingFar;
    [SerializeField] private RectTransform alertMark; // 頭上的驚嘆號
    [SerializeField] private UIBurst splash;          // 落地的水花
    [SerializeField] private AudioSource sfx;         // 可留空
    [SerializeField] private AudioClip startleSound;

    // 每個姿勢：身體傾斜、脖子 9 個方向角、頭的角度（度，順時針為正）
    private static readonly float[] Rest = { 0f, -161f, -145f, -121f, -82f, -49f, -45f, -71f, -117f, -162f, 0f };
    private static readonly float[] Back = { 3f, -155f, -100f, -68f, -26f, -24f, -60f, -108f, -140f, -172f, -5f };
    private static readonly float[] Arch = { -7f, -150f, -128f, -112f, -122f, -165f, -218f, -250f, -258f, -244f, -44f };
    private static readonly float[] Dip = { -13f, -168f, -160f, -160f, -188f, -232f, -262f, -276f, -280f, -272f, -70f };

    private static readonly float[] Alert = { 7f, -140f, -122f, -106f, -94f, -86f, -86f, -96f, -118f, -156f, 9f };

    // 低頭的過程：先縮一下，拱起脖子，探進水裡停一會，再收著脖子抬起來（才不會撞到旁邊的泡泡）
    private static readonly float[][] Poses = { Rest, Back, Arch, Dip, Dip, Arch, Back, Rest };
    private static readonly float[] Times = { 0f, 0.5f, 1.15f, 1.65f, 2.75f, 3.35f, 4.05f, 4.8f };
    private const float InWater = 1.5f, OutOfWater = 2.9f;
    private const float StartleTime = 1.35f, HopTime = 0.42f;

    private readonly float[] pose = new float[11];
    private readonly float[] angles = new float[9];
    private float dipAt, blinkAt, startledAt;
    private bool settled = true, landed = true;

    private void OnEnable()
    {
        dipAt = Time.unscaledTime + firstDip;
        blinkAt = Time.unscaledTime + 1.2f;
        startledAt = -100f;
        settled = landed = true;
        Update();
    }

    public void OnPointerDown(PointerEventData e)
    {
        if (Time.unscaledTime - startledAt < StartleTime) return;
        startledAt = Time.unscaledTime;
        settled = landed = false;
        if (sfx != null && startleSound != null) sfx.PlayOneShot(startleSound);
    }

    private void Update()
    {
        float now = Time.unscaledTime, scared = now - startledAt;
        float fright = Mathf.SmoothStep(0f, 1f, Mathf.Min(scared / 0.1f, (StartleTime - scared) / 0.45f)); // 0 = 平常，1 = 整隻伸直
        if (!settled && fright >= 1f)
        {
            settled = true;
            dipAt = now + Random.Range(dipEvery.x, dipEvery.y); // 正在低頭也直接打斷，過一陣子再繼續覓食
        }
        float t = now - dipAt;
        if (t > Times[Times.Length - 1])
        {
            dipAt = now + Random.Range(dipEvery.x, dipEvery.y);
            t = -1f;
        }
        ShowFright(scared);

        float calm = 1f - Mathf.Clamp01(Mathf.Min(t + 0.4f, Times[Times.Length - 1] + 0.4f - t) / 0.4f); // 低頭時暫停平常的小動作
        float breath = Mathf.Sin(now * 1.7f);
        float look = calm * (0.16f + 0.16f * Mathf.Sin(now * 0.8f));
        Sample(Mathf.Clamp(t, 0f, Times[Times.Length - 1]));
        for (int i = 0; i < pose.Length; i++) pose[i] = Mathf.Lerp(pose[i] + (Back[i] - Rest[i]) * look, Alert[i], fright);

        bool feeding = t > InWater && t < OutOfWater;
        float peck = feeding ? Mathf.Sin((t - InWater) / (OutOfWater - InWater) * Mathf.PI) * Mathf.Sin(t * 13f) : 0f; // 在水裡啄幾下
        for (int i = 0; i < angles.Length; i++) angles[i] = pose[i + 1] + peck * 1.5f;

        float headAngle = pose[10] + peck * 4f + calm * 2f * Mathf.Sin(now * 1.1f);
        body.localEulerAngles = new Vector3(0f, 0f, -pose[0]);
        body.localScale = new Vector3(1f, 1f + 0.008f * breath, 1f);
        head.localPosition = (Vector2)neck.transform.localPosition + neck.Bend(angles);
        head.localEulerAngles = new Vector3(0f, 0f, pose[0] - headAngle);
        alertMark.localPosition = head.localPosition + new Vector3(70f, 175f, 0f);
        alertMark.localEulerAngles = new Vector3(0f, 0f, pose[0] - 8f);
        crest.localEulerAngles = new Vector3(0f, 0f, headAngle * 0.35f + 4f * Mathf.Sin(now * 1.3f)); // 頭羽比較軟，慢半拍

        if (now > blinkAt + 0.13f) blinkAt = now + Random.Range(1.8f, 4.5f);
        eyelid.SetActive(now > blinkAt && fright <= 0f);
        beakRipple.Strength = feeding ? 1f : 0f;
    }

    // 跳起來、張開翅膀拍幾下、冒出驚嘆號，落地濺水花
    private void ShowFright(float s)
    {
        bool active = s < StartleTime;
        float u = Mathf.Clamp01(s / HopTime);
        ((RectTransform)transform).anchoredPosition = new Vector2(0f, active ? 150f * u * (1f - u) : 0f);
        if (!landed && u >= 1f)
        {
            landed = true;
            splash.Play();
        }

        float open = active ? Mathf.SmoothStep(0f, 1f, Mathf.Min(s / 0.12f, (1.05f - s) / 0.25f)) : 0f;
        float flap = 26f * Mathf.Sin(s * 32f);
        wingNear.gameObject.SetActive(open > 0f);
        wingFar.gameObject.SetActive(open > 0f);
        wingNear.localScale = wingFar.localScale = new Vector3(open, open, 1f);
        wingNear.localEulerAngles = new Vector3(0f, 0f, -8f - flap);
        wingFar.localEulerAngles = new Vector3(0f, 0f, 22f - flap * 0.8f);

        float mark = active ? Mathf.Min((s - 0.05f) / 0.14f, (1f - s) / 0.12f) : 0f;
        alertMark.gameObject.SetActive(mark > 0f);
        float pop = Mathf.Clamp01(mark);
        alertMark.localScale = Vector3.one * (pop * (1f + 0.35f * Mathf.Sin(pop * Mathf.PI)));
    }

    /// <summary>在關鍵姿勢之間平滑內插；到了轉折點速度歸零，不會衝過頭。</summary>
    private void Sample(float t)
    {
        int k = 0;
        while (k < Times.Length - 2 && t > Times[k + 1]) k++;
        float span = Times[k + 1] - Times[k], u = (t - Times[k]) / span, u2 = u * u, u3 = u2 * u;
        for (int i = 0; i < pose.Length; i++)
        {
            pose[i] = (2f * u3 - 3f * u2 + 1f) * Poses[k][i] + (u3 - 2f * u2 + u) * span * Slope(k, i)
                      + (3f * u2 - 2f * u3) * Poses[k + 1][i] + (u3 - u2) * span * Slope(k + 1, i);
        }
    }

    private static float Slope(int k, int i)
    {
        if (k == 0 || k == Times.Length - 1) return 0f;
        float before = (Poses[k][i] - Poses[k - 1][i]) / (Times[k] - Times[k - 1]);
        float after = (Poses[k + 1][i] - Poses[k][i]) / (Times[k + 1] - Times[k]);
        return before * after <= 0f ? 0f : 2f * before * after / (before + after);
    }
}
