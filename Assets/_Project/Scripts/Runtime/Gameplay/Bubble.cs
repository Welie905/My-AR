using UnityEngine;

/// <summary>
/// 一顆泡泡：裡面裝一件廢棄物或遺失物。被戳到時加分、播特效與音效，然後消失。
/// 每種收集物做一個 Prefab，在 Inspector 設定名稱、分數與小知識。
/// </summary>
[RequireComponent(typeof(Collider))]
public class Bubble : MonoBehaviour
{
    [Header("收集物")]
    [SerializeField] private string itemName = "寶特瓶";
    [SerializeField] private bool isLostItem;      // 勾選 = 小學生遺失物（算進過關件數）
    [SerializeField] private int scoreValue = 10;
    [TextArea] [SerializeField] private string ecoFact;
    [SerializeField] private Sprite icon;          // 圖鑑格子顯示的圖，可留空（留空只顯示名稱）

    public string ItemName => itemName;
    public bool IsLostItem => isLostItem;
    public string EcoFact => ecoFact;
    public Sprite Icon => icon;

    [Header("回饋")]
    [SerializeField] private GameObject popEffectPrefab;
    [SerializeField] private AudioClip popSound;

    [Header("漂浮")]
    [SerializeField] private float floatHeight = 0.005f;
    [SerializeField] private float floatSpeed = 1.5f;

    private Vector3 startLocalPosition;
    private float phase;
    private bool popped;

    private void Start()
    {
        startLocalPosition = transform.localPosition;
        phase = Random.value * 10f;
    }

    private void Update()
    {
        transform.localPosition = startLocalPosition
            + Vector3.up * (Mathf.Sin((Time.time + phase) * floatSpeed) * floatHeight);
    }

    public void Pop()
    {
        if (popped) return;
        GameManager game = GameManager.Instance;
        if (game == null || !game.Collect(new CollectedItem(itemName, isLostItem, scoreValue, ecoFact))) return;

        popped = true;
        if (popEffectPrefab != null) Instantiate(popEffectPrefab, transform.position, transform.rotation);
        if (popSound != null) AudioSource.PlayClipAtPoint(popSound, transform.position);
        Destroy(gameObject);
    }
}
