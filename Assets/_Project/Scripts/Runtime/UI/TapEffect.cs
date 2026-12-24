using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.UI;

/// <summary>
/// 點到畫面任何地方，都像點到水面：盪開兩圈水波，冒出幾顆小泡泡往上飄。純裝飾，不擋點擊。
/// 掛在 GameCanvas/TapEffect；第一個子物件是範本（Ring1、Ring2、Burst）。
/// </summary>
public class TapEffect : MonoBehaviour
{
    private const int PoolSize = 4; // 連點時最多同時幾個

    [SerializeField] private InputActionReference tapAction; // BubbleControls/Gameplay/Tap
    [SerializeField] private float ringSize = 300f;          // 水波最大直徑（Canvas 單位），要比手指大才看得到
    [SerializeField] private float ringTime = 0.55f;

    private class Splash
    {
        public RectTransform Root;
        public Graphic[] Rings;
        public UIBurst Burst;
        public float At = -100f;
    }

    private readonly Splash[] pool = new Splash[PoolSize];
    private Canvas canvas;
    private int next;

    private void Awake()
    {
        canvas = GetComponentInParent<Canvas>();
        GameObject template = transform.GetChild(0).gameObject;
        for (int i = 0; i < PoolSize; i++)
        {
            Transform root = (i == 0 ? template : Instantiate(template, transform)).transform;
            pool[i] = new Splash
            {
                Root = (RectTransform)root,
                Rings = new[] { root.Find("Ring1").GetComponent<Graphic>(), root.Find("Ring2").GetComponent<Graphic>() },
                Burst = root.GetComponentInChildren<UIBurst>()
            };
        }
    }

    private void OnEnable()
    {
        if (tapAction == null)
        {
            Debug.LogError($"{name}: TapEffect 未指派 Tap Action。", this);
            enabled = false;
            return;
        }
        tapAction.action.performed += OnTap;
        tapAction.action.Enable(); // 和 BubbleTapInput 共用，由它負責停用
    }

    private void OnDisable()
    {
        if (tapAction != null) tapAction.action.performed -= OnTap;
    }

    private void OnTap(InputAction.CallbackContext context)
    {
        if (context.control.device is Pointer pointer) Play(pointer.position.ReadValue());
    }

    private void Play(Vector2 screenPoint)
    {
        RectTransformUtility.ScreenPointToLocalPointInRectangle((RectTransform)transform, screenPoint, canvas.worldCamera, out Vector2 local);
        Splash splash = pool[next];
        next = (next + 1) % PoolSize;
        splash.Root.localPosition = local;
        splash.At = Time.unscaledTime;
        splash.Burst.Play();
    }

    private void Update()
    {
        foreach (Splash splash in pool)
        {
            for (int i = 0; i < splash.Rings.Length; i++)
            {
                float k = (Time.unscaledTime - splash.At - i * 0.1f) / ringTime; // 第二圈慢一點點
                bool visible = k >= 0f && k < 1f;
                splash.Rings[i].canvasRenderer.SetAlpha(visible ? 1f - k * k * k : 0f);
                if (!visible) continue;
                float size = ringSize * (1f - i * 0.35f) * (0.15f + 0.85f * (1f - (1f - k) * (1f - k)));
                splash.Rings[i].rectTransform.sizeDelta = new Vector2(size, size);
            }
        }
    }
}
