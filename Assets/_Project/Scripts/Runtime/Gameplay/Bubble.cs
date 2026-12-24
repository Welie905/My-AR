using System;
using System.Collections;
using UnityEngine;
using Random = UnityEngine.Random;

/// <summary>
/// 一顆泡泡：裡面裝一件廢棄物或遺失物。出現時長大，漂浮時輕輕搖晃；
/// 被戳到時加分、放大炸開、播特效與音效、手機震動，然後消失。
/// 每種收集物做一個 Prefab，在 Inspector 設定名稱、分數與小知識。
/// </summary>
[RequireComponent(typeof(Collider))]
public class Bubble : MonoBehaviour
{
    /// <summary>任何泡泡被戳破時通知（給「+10」飄字等畫面回饋用）。</summary>
    public static event Action<Bubble> Popped;
    public static event Action<Bubble> Surfaced; // 從水面冒出來的那一刻

    [Header("收集物")]
    [SerializeField] private string itemName = "寶特瓶";
    [SerializeField] private bool isLostItem;      // 勾選 = 小學生遺失物（算進過關件數）
    [SerializeField] private int scoreValue = 10;
    [TextArea] [SerializeField] private string ecoFact;
    [SerializeField] private string popMessage;    // 戳破時飄出的字，留空 = 「+分數」
    [SerializeField] private Sprite icon;          // 圖鑑格子顯示的圖，可留空（留空只顯示名稱）

    public string ItemName => itemName;
    public bool IsLostItem => isLostItem;
    public int ScoreValue => scoreValue;
    public string EcoFact => ecoFact.Replace(' ', '\u00A0'); // uGUI Text 會優先在空白處斷行，中文夾數字時會斷得很怪
    public string PopMessage => popMessage;
    public Sprite Icon => icon;

    [Header("回饋")]
    [SerializeField] private GameObject popEffectPrefab;
    [SerializeField] private AudioClip popSound;
    [SerializeField] private bool vibrateOnPop = true;   // 只在手機上有作用

    [Header("漂浮")]
    [SerializeField] private float floatHeight = 0.005f;
    [SerializeField] private float floatSpeed = 1.5f;
    [SerializeField] private float spinSpeed = 25f;      // 繞垂直軸慢慢轉（度／秒）
    [SerializeField] private float breathe = 0.03f;      // 大小微微呼吸的幅度（3%）
    [SerializeField] private float growTime = 0.35f;     // 出現時從 0 長大的時間
    [SerializeField] private float riseTime = 0.9f;      // 從水裡浮到定位的時間，0 = 直接出現在定位
    [SerializeField] private float riseFrom = -0.02f;    // 從圖卡上方多高開始浮（負的 = 水面下）

    private Vector3 startLocalPosition;
    private Vector3 baseScale;
    private float phase;
    private float bornTime;
    private bool popped;

    private void Start()
    {
        startLocalPosition = transform.localPosition;
        baseScale = transform.localScale;
        phase = Random.value * 10f;
        bornTime = Time.time;
        transform.localScale = Vector3.zero;
        Surfaced?.Invoke(this);
    }

    private void Update()
    {
        if (popped) return;
        float t = Time.time + phase;
        float left = riseTime > 0f ? 1f - Mathf.Clamp01((Time.time - bornTime) / riseTime) : 0f; // 1 = 還在水裡，0 = 到定位
        Vector3 home = startLocalPosition;
        home.y = Mathf.Lerp(home.y, riseFrom, left * left);
        transform.localPosition = home + Vector3.up * (Mathf.Sin(t * floatSpeed) * floatHeight * (1f - left));
        transform.Rotate(0f, spinSpeed * Time.deltaTime, 0f, Space.Self);
        float grow = EaseOutBack(Mathf.Clamp01((Time.time - bornTime) / growTime));
        transform.localScale = baseScale * (grow * (1f + Mathf.Sin(t * 2.3f) * breathe));
    }

    public void Pop()
    {
        if (popped) return;
        GameManager game = GameManager.Instance;
        if (game == null || !game.Collect(new CollectedItem(itemName, isLostItem, scoreValue, ecoFact, icon))) return;

        popped = true;
        GetComponent<Collider>().enabled = false;
        Popped?.Invoke(this);
        if (popEffectPrefab != null) Instantiate(popEffectPrefab, transform.position, Quaternion.identity);
        if (popSound != null) AudioSource.PlayClipAtPoint(popSound, transform.position);
        if (vibrateOnPop) Vibrate();
        StartCoroutine(PopRoutine());
    }

    private static void Vibrate()
    {
#if UNITY_ANDROID || UNITY_IOS
        Handheld.Vibrate();
#endif
    }

    // 先撐大再消失，像泡泡被戳破的瞬間。
    private IEnumerator PopRoutine()
    {
        Vector3 from = transform.localScale;
        const float duration = 0.09f;
        for (float t = 0f; t < duration; t += Time.deltaTime)
        {
            transform.localScale = from * Mathf.Lerp(1f, 1.35f, t / duration);
            yield return null;
        }
        Destroy(gameObject);
    }

    private static float EaseOutBack(float x)
    {
        const float c1 = 1.70158f, c3 = c1 + 1f;
        return 1f + c3 * Mathf.Pow(x - 1f, 3f) + c1 * Mathf.Pow(x - 1f, 2f);
    }
}
