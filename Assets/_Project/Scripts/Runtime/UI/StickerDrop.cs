using UnityEngine;
using UnityEngine.UI;

/// <summary>結算時撿到的貼紙：從畫面上方掉下來、貼上去晃一下，然後數量才跳出來。掛在格子範本上。</summary>
public class StickerDrop : MonoBehaviour
{
    [SerializeField] private RectTransform icon;
    [SerializeField] private Graphic count;
    [SerializeField] private float fallTime = 0.42f;

    private const float SoundLead = 0.1f; // 音效最大聲的地方在開始後 0.1 秒，提早播才會對上落地

    private Vector2 home;
    private float height, tilt, landAt = -1f;
    private AudioSource sfx;
    private AudioClip landSound;
    private bool sounded;

    /// <summary>delay 秒後開始掉，回傳落地的時間（Time.unscaledTime）。</summary>
    public float Drop(float delay, AudioSource source, AudioClip clip)
    {
        home = icon.anchoredPosition;
        height = ((RectTransform)GetComponentInParent<Canvas>().rootCanvas.transform).rect.height;
        tilt = Random.Range(-5f, 5f); // 像手貼的，每張歪一點點
        landAt = Time.unscaledTime + delay + fallTime;
        sfx = source;
        landSound = clip;
        sounded = false;
        Update();
        return landAt;
    }

    private void Update()
    {
        if (landAt < 0f) return;
        float t = Time.unscaledTime - landAt;
        if (!sounded && t > -SoundLead)
        {
            sounded = true;
            if (sfx != null && landSound != null) sfx.PlayOneShot(landSound, 0.7f);
        }
        float left = Mathf.Clamp01(-t / fallTime); // 1 = 還在最上面，0 = 落地
        icon.anchoredPosition = home + Vector2.up * (height * (1f - (1f - left) * (1f - left)));
        icon.localEulerAngles = new Vector3(0f, 0f, tilt * (1f + 9f * left));

        float after = Mathf.Max(0f, t), wobble = t < 0f ? 0f : Mathf.Exp(-9f * after) * Mathf.Cos(after * 24f);
        icon.localScale = new Vector3(1f + 0.2f * wobble, 1f - 0.24f * wobble, 1f);
        float shown = Mathf.Clamp01((t - 0.08f) / 0.18f);
        count.rectTransform.localScale = Vector3.one * (shown * (1f + 0.5f * Mathf.Sin(shown * Mathf.PI)));
        if (t > 1f) landAt = -1f;
    }
}
